#!/usr/bin/env python3
"""
Relax Mode - Instagram otomatik urun paylasim botu
---------------------------------------------------
Ticimax'in Facebook (Meta) urun XML'ini okur, stokta olan ve daha once
paylasilmamis bir urun secer, Instagram'a post (istege bagli story) atar.

Sadece Python standart kutuphanesi kullanir; ek paket gerekmez.

Ayarlar ortam degiskenleriyle verilir (GitHub'da "Secrets" ve "Variables"):
  FEED_URL        : Ticimax Facebook urun XML linki            (zorunlu)
  IG_USER_ID      : Instagram isletme hesabi kimligi            (zorunlu)
  ACCESS_TOKEN    : Facebook sayfa erisim anahtari (token)      (zorunlu)
  POSTS_PER_RUN   : Her calismada kac urun paylasilsin (vars. 1)
  POST_STORY      : "1" ise posttaki gorseli ayrica story olarak da atar
  MODE            : "post" ya da "story" (elle calistirmada); bos ise zamanlamadan anlasilir
  SCHEDULE        : GitHub zamanlamasi (otomatik doldurulur); dakikasi 1 olanlar story
  HASHTAGS        : Aciklamanin sonuna eklenecek etiketler
  CTA_TEXT        : Cagri cumlesi (vars. "Satin almak icin profildeki linke tiklayin")
  DRY_RUN         : "1" ise paylasmaz, sadece secilen urunu ve aciklamayi yazar
  GRAPH_VERSION   : Graph API surumu (vars. v25.0)
  SHOW_DISCOUNT   : "0" ise indirim yuzdesi yazilmaz, sadece fiyat yazilir (vars. 1)
  INCLUDE_DESC    : "1" ise urun aciklamasinin ilk kismi da eklenir (vars. 0)
  IMAGE_FIX       : "0" ise uygun olmayan gorseller duzeltilmez, atlanir (vars. 1)
  STORY_FIT       : "cover" = story gorseli ekrani doldurur, kenarlar kirpilir (vars.)
                    "contain" = gorselin tamami gorunur, bosluklar beyaz
  POST_FIT        : Ayni secenek postlar icin (vars. "contain")
  MIN_WIDTH       : Paylasilacak kaynak gorselin en az genisligi, piksel (vars. 720).
                    Daha kucuk gorseller bulanik gorunecegi icin hic paylasilmaz.
  STORY_CATEGORIES: Story'lerin secilecegi kategoriler, "||" ile ayrilmis
                    (ornek "Kadın > Elbise||Erkek"). Bos ise tum urunler.
  POST_CATEGORIES : Ayni sekilde postlar icin (bos ise tum urunler)
  STORY_PLAN      : Haftalik story plani (JSON): {"1": ["Kadın > Elbise"], ... "7": [...]}
                    1 = Pazartesi ... 7 = Pazar
  STORY_TODAY     : Sadece bir gun icin secim (JSON): {"date": "2026-11-24", "cats": [...]}
  SITE_CATEGORIES : Sitedeki kategori/koleksiyon sayfalari (JSON liste):
                    [{"name": "2027 Sonbahar/Kış Koleksiyonu",
                      "url": "https://www.relaxmode.com.tr/2027-sonbaharkis-koleksiyonu"}]
                    Program bu sayfalardaki urun linklerini okuyup XML'deki urunlerle eslestirir.
  VARS_JSON       : GitHub'daki tum Variables (workflow otomatik verir); yukaridaki
                    ayarlar ortamda yoksa buradan okunur.
"""

import html
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posted.json")
GRAPH_VERSION = os.environ.get("GRAPH_VERSION", "v25.0")
GRAPH = f"https://graph.facebook.com/{GRAPH_VERSION}"
UA = "Mozilla/5.0 (RelaxModeInstaBot)"


# ----------------------------------------------------------------- yardimcilar
_VARS = None


def _vars():
    global _VARS
    if _VARS is None:
        try:
            _VARS = json.loads(os.environ.get("VARS_JSON") or "{}") or {}
        except json.JSONDecodeError:
            _VARS = {}
    return _VARS


def env(name, default=None, required=False):
    val = os.environ.get(name, "").strip() or str(_vars().get(name, "")).strip()
    if not val:
        if required:
            sys.exit(f"HATA: '{name}' ayari eksik. GitHub Secrets/Variables bolumune ekleyin.")
        return default
    return val


def http_get(url, max_bytes=None, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(max_bytes) if max_bytes else r.read()


def graph(method, path, params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{GRAPH}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}", headers={"User-Agent": UA})
    else:
        req = urllib.request.Request(url, data=data, method="POST", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            msg = json.loads(body)["error"]["message"]
        except Exception:
            msg = body
        raise RuntimeError(f"Instagram API hatasi ({e.code}): {msg}") from None


def local(tag):
    return tag.rsplit("}", 1)[-1].lower()


# ------------------------------------------------------------------ XML okuma
def parse_feed(xml_bytes):
    """Meta/Google formatindaki (g:id, g:title ...) XML'i urun listesine cevirir.
    Namespace'li ve namespace'siz etiketlerin ikisini de kabul eder."""
    root = ET.fromstring(xml_bytes)
    products = []
    for node in root.iter():
        if local(node.tag) not in ("item", "entry"):
            continue
        p = {}
        extra_images = []
        for child in node:
            key = local(child.tag)
            text = (child.text or "").strip()
            if key == "link" and not text:
                text = child.attrib.get("href", "")
            if key == "additional_image_link" and text:
                extra_images.append(text)
            elif text and key not in p:
                p[key] = text
        p["_images"] = [p.get("image_link")] + extra_images if p.get("image_link") else extra_images
        if p.get("id") and p["_images"]:
            products.append(p)
    return products


def parse_price(s):
    """'899.90 TRY' / '899,90 TL' -> 899.90"""
    if not s:
        return None
    m = re.search(r"[\d.,]+", s)
    if not m:
        return None
    num = m.group(0)
    if "," in num and "." in num:          # 1.299,90 veya 1,299.90
        if num.rfind(",") > num.rfind("."):
            num = num.replace(".", "").replace(",", ".")
        else:
            num = num.replace(",", "")
    elif "," in num:
        num = num.replace(",", ".")
    try:
        return float(num)
    except ValueError:
        return None


def tl(amount):
    s = f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s[:-3] if s.endswith(",00") else s


def in_stock(p):
    a = p.get("availability", "in stock").lower().replace("_", " ")
    return a in ("in stock", "instock", "available for order", "preorder", "stokta")


def clean_text(s, limit=280):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


# ------------------------------------------------------ gorsel uygunluk testi
def jpeg_size(data):
    """JPEG baslik bilgisinden (genislik, yukseklik) okur."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h = int.from_bytes(data[i + 5:i + 7], "big")
            w = int.from_bytes(data[i + 7:i + 9], "big")
            return w, h
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg_len
    return None


def hires(url):
    """Ticimax XML'i kucuk boy gorsel linki veriyor (/UrunResimleri/dosya.jpg).
    Sitedeki urun sayfalari ayni dosyanin buyuk halini /UrunResimleri/buyuk/ altindan kullaniyor."""
    return re.sub(r"(/UrunResimleri/)(?!(buyuk|thumb|kucuk|orjinal)/)", r"\1buyuk/", url, flags=re.I)


def candidate_images(p, limit=6):
    """Once buyuk boy, sonra XML'deki orijinal link; tekrarlar atilir."""
    out = []
    for img in [i for i in p["_images"] if i][:limit]:
        for u in (hires(img), img):
            if u not in out:
                out.append(u)
    return out


def source_size(url):
    try:
        return jpeg_size(http_get(url, max_bytes=512 * 1024, timeout=30))
    except Exception:
        return None


def min_width():
    try:
        return int(env("MIN_WIDTH", "720"))
    except ValueError:
        return 720


def sharp_source(p):
    """Bulanik gorunmeyecek kadar buyuk ilk JPEG kaynak gorsel; yoksa None."""
    need = min_width()
    for img in candidate_images(p):
        size = source_size(img)
        if not size:
            continue
        if size[0] >= need:
            return img, size
        print(f"  - {p['id']} gorsel cok kucuk ({size[0]}x{size[1]}), atlandi: {img}")
    return None, None


def usable_image(url):
    """Instagram postu icin: JPEG olmali, en/boy orani 4:5 ile 1.91:1 arasinda olmali."""
    try:
        data = http_get(url, max_bytes=512 * 1024, timeout=30)
    except Exception as e:
        return False, f"indirilemedi ({e})"
    size = jpeg_size(data)
    if not size:
        return False, "JPEG degil (Instagram sadece JPEG kabul ediyor)"
    w, h = size
    if w < min(min_width(), 1080) and "wsrv.nl" not in url:
        return False, f"cok kucuk ({w}x{h}); bulanik gorunur"
    ratio = w / h
    if ratio < 0.8 or ratio > 1.91:
        return False, f"orani uygun degil ({w}x{h}); 4:5 ile 1.91:1 arasinda olmali"
    return True, f"{w}x{h}"


def fixed_image_url(url):
    """Gorseli beyaz kenarlarla 1080x1350 (4:5) JPEG'e ceviren ucretsiz,
    hesap gerektirmeyen gorsel servisi (wsrv.nl) uzerinden yeni link uretir.
    Urunun tamami gorunur, kirpilmaz."""
    return wsrv(url, 1080, 1350, env("POST_FIT", "contain"))


def wsrv(url, w, h, fit):
    """Ucretsiz gorsel servisi (wsrv.nl) ile boyutlandirilmis JPEG link.
    cover: ekrani doldurur, en onemli bolgeyi ortada tutarak kenarlari kirpar.
    contain: gorselin tamami gorunur, bosluklar beyaz."""
    params = {"url": url, "w": w, "h": h, "output": "jpg", "q": 90}
    if fit == "cover":
        params.update({"fit": "cover", "a": "attention"})
    else:
        params.update({"fit": "contain", "cbg": "white"})
    return "https://wsrv.nl/?" + urllib.parse.urlencode(params)


def choose_image(p):
    images = candidate_images(p)
    for img in images:
        ok, info = usable_image(img)
        if ok:
            return img
        print(f"  - {p['id']} gorsel uygun degil: {info}")
    src, _ = sharp_source(p)
    if env("IMAGE_FIX", "1") == "1" and src:
        fixed = fixed_image_url(src)
        ok, info = usable_image(fixed)
        if ok:
            print(f"  + {p['id']} gorseli 4:5 formatina cevrildi ({info})")
            return fixed
        print(f"  - {p['id']} gorsel duzeltilemedi: {info}")
    return None


def story_image_url(url):
    """Story icin 1080x1920 (9:16) beyaz zeminli JPEG link (wsrv.nl)."""
    return wsrv(url, 1080, 1920, env("STORY_FIT", "cover"))


def is_jpeg(url):
    try:
        return http_get(url, max_bytes=4, timeout=30)[:2] == b"\xff\xd8"
    except Exception:
        return False


def choose_story_image(p):
    src, size = sharp_source(p)
    if not src:
        print(f"  - {p['id']} yeterince net gorsel yok (en az {min_width()} px genislik gerekli); urun atlandi")
        return None
    print(f"  + {p['id']} kaynak gorsel {size[0]}x{size[1]}: {src}")
    if env("IMAGE_FIX", "1") == "1":
        fixed = story_image_url(src)
        if is_jpeg(fixed):
            return fixed
        print(f"  - {p['id']} story gorseli 9:16'ya cevrilemedi, orijinal kullaniliyor")
    return src


# ---------------------------------------------------------------- urun secimi
# Post ve story'ler urunleri birbirinden bagimsiz sirayla dolasir.
KEYS = {
    "post":  {"posted": "posted",       "skipped": "skipped"},
    "story": {"posted": "story_posted", "skipped": "story_skipped"},
}


def group_key(p):
    return p.get("item_group_id") or p["id"]


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"posted": [], "skipped": {}, "history": []}


def save_state(state):
    state["history"] = state.get("history", [])[-500:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ kategoriler
def tr_lower(s):
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


def tr_title(s):
    def cap(w):
        if not w:
            return w
        first = {"i": "İ", "ı": "I"}.get(w[0], w[0].upper())
        return first + w[1:]
    return " ".join(cap(w) for w in tr_lower(s).split())


def norm(s):
    return re.sub(r"\s+", " ", tr_lower(s)).strip()


# Urun adinin basindaki kelimeden cinsiyet (XML'de kategori cinsiyete gore ayrilmiyor)
GENDERS = [("erkek çocuk", "Çocuk"), ("kız çocuk", "Çocuk"), ("çocuk", "Çocuk"),
           ("kadın", "Kadın"), ("bayan", "Kadın"), ("erkek", "Erkek"), ("erkak", "Erkek"),
           ("unisex", "Unisex")]


def gender(p):
    t = norm(p.get("title", ""))
    for key, val in GENDERS:
        if t == key or t.startswith(key + " "):
            return val
    return None


def cat_parts(p):
    raw = html.unescape(p.get("product_type") or p.get("google_product_category") or "")
    parts = [tr_title(x) for x in re.split(r"\s*>\s*", raw) if x.strip()]
    g = gender(p)
    if g and (not parts or norm(parts[0]) != norm(g)):
        parts = [g] + parts
    return parts


def link_path(u):
    try:
        path = urllib.parse.unquote(urllib.parse.urlparse(u).path)
    except ValueError:
        return ""
    return path.rstrip("/").lower()


SITE = {}   # site kategorisi adi -> o sayfadaki urun link yollari


def load_site_categories(state, products):
    """Panelde eklenen site kategori/koleksiyon sayfalarini (tum sayfalari) okuyup
    XML'deki urunlerle eslestirir. Sonuc 6 saat saklanir; site acilmazsa son sonuc kullanilir."""
    SITE.clear()
    try:
        cfg = json.loads(env("SITE_CATEGORIES", "") or "[]")
    except json.JSONDecodeError:
        print("UYARI: SITE_CATEGORIES okunamadi.")
        return
    if not isinstance(cfg, list) or not cfg:
        return
    feed_paths = {link_path(p.get("link", "")) for p in products if p.get("link")}
    cache = state.setdefault("site_cache", {})
    now = datetime.now(timezone.utc)
    for item in cfg:
        name, url = (item or {}).get("name", "").strip(), (item or {}).get("url", "").strip()
        if not name or not url:
            continue
        old = cache.get(url)
        fresh = old and (now - datetime.fromisoformat(old["at"])) < timedelta(hours=6)
        if fresh:
            SITE[name] = set(old["paths"])
            continue
        found = set()
        try:
            for page in range(1, 31):
                page_url = url if page == 1 else f"{url}{'&' if '?' in url else '?'}sayfa={page}"
                body = http_get(page_url, timeout=40).decode("utf-8", errors="replace")
                hrefs = re.findall(r"""href\s*=\s*["']([^"'#]+)""", body)
                matched = {link_path(urllib.parse.urljoin(url, h)) for h in hrefs} & feed_paths
                new = matched - found
                if not new:
                    break
                found |= new
            print(f"Site kategorisi '{name}': {len(found)} urun bulundu ({page} sayfa okundu)")
            cache[url] = {"paths": sorted(found), "at": now.isoformat(timespec="seconds")}
            SITE[name] = found
        except Exception as e:
            print(f"UYARI: '{name}' sayfasi okunamadi ({e}); son kayitli liste kullaniliyor.")
            SITE[name] = set(old["paths"]) if old else set()


def category_list(products):
    """Panel icin: XML kategorileri (cinsiyete gore ust kategori dahil), site
    kategorileri ve stoktaki urun sayilari. [ad, sayi, tur]"""
    counts, names, seen = {}, {}, set()
    site_counts = {n: 0 for n in SITE}
    for p in products:
        if not in_stock(p) or group_key(p) in seen:
            continue
        seen.add(group_key(p))
        parts = cat_parts(p)
        for i in range(1, len(parts) + 1):
            path = " > ".join(parts[:i])
            key = norm(path)                      # "KADIN" ile "Kadın" ayni kategori
            names.setdefault(key, path)
            counts[key] = counts.get(key, 0) + 1
        lp = link_path(p.get("link", ""))
        for n, paths in SITE.items():
            if lp in paths:
                site_counts[n] += 1
    out = [[n, c, "site"] for n, c in site_counts.items()]
    out += [[names[k], counts[k], "xml"] for k in sorted(counts)]
    return out


def now_tr():
    return datetime.now(timezone(timedelta(hours=3)))


def story_day():
    """Story gunu: gece 00:00-05:59 arasi paylasimlar bir onceki gune sayilir
    (ornek: 00:01 story'si o gunun son story'sidir)."""
    n = now_tr()
    if n.hour < 6:
        n -= timedelta(days=1)
    return n


def _json_var(name):
    try:
        v = json.loads(env(name, "") or "null")
        return v if isinstance(v, dict) else None
    except json.JSONDecodeError:
        print(f"UYARI: {name} ayari okunamadi, yok sayiliyor.")
        return None


def selected_categories(mode):
    if mode == "story":
        day = story_day()
        today = _json_var("STORY_TODAY")
        if today and today.get("date") == day.date().isoformat():
            print("Kategori kaynagi: sadece bugun icin yapilan secim")
            return [c for c in today.get("cats", []) if c]
        plan = _json_var("STORY_PLAN") or {}
        cats = [c for c in plan.get(str(day.isoweekday()), []) if c]
        if cats:
            print("Kategori kaynagi: haftalik plan")
            return cats
    raw = env("STORY_CATEGORIES" if mode == "story" else "POST_CATEGORIES", "")
    return [c.strip() for c in raw.split("||") if c.strip()]


def in_categories(p, cats):
    path = norm(" > ".join(cat_parts(p)))
    lp = None
    for c in cats:
        site = next((paths for n, paths in SITE.items() if norm(n) == norm(c)), None)
        if site is not None:
            lp = lp if lp is not None else link_path(p.get("link", ""))
            if lp in site:
                return True
            continue
        c = norm(" > ".join(x.strip() for x in re.split(r"\s*>\s*", c)))
        if path == c or path.startswith(c + " > "):
            return True
    return False


def pick_candidates(products, state, mode):
    """Her urun grubundan (bedenler/renkler) tek temsilci; stokta; paylasilmamis;
    secili kategorilerde. Once indirimdekiler, sonra digerleri; rastgele sira."""
    k = KEYS[mode]
    groups = {}
    for p in products:
        if in_stock(p):
            groups.setdefault(group_key(p), p)
    cats = selected_categories(mode)
    if cats:
        filtered = {g: p for g, p in groups.items() if in_categories(p, cats)}
        if filtered:
            print(f"Kategori filtresi: {', '.join(cats)} -> {len(filtered)} urun")
            groups = filtered
        else:
            print(f"UYARI: Secili kategorilerde ({', '.join(cats)}) stokta urun yok; tum urunlerden seciliyor.")
    posted = set(state.get(k["posted"], []))
    skipped = state.get(k["skipped"], {})
    pool = [p for g, p in groups.items() if g not in posted and g not in skipped]
    if not pool and groups:
        print("Bu urunlerin hepsi paylasildi; bu urunler icin liste sifirlaniyor ve basa donuluyor.")
        state[k["posted"]] = [g for g in state.get(k["posted"], []) if g not in groups]
        pool = [p for g, p in groups.items() if g not in skipped]
    on_sale = [p for p in pool if is_on_sale(p)]
    regular = [p for p in pool if not is_on_sale(p)]
    random.shuffle(on_sale)
    random.shuffle(regular)
    return on_sale + regular


def is_on_sale(p):
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    return bool(price and sale and sale < price)


def clean_title(p):
    title = clean_text(p.get("title", ""), 120)
    return re.sub(r"\s*-+\s*[A-Za-z]*\d[\w-]*\s*$", "", title)   # "... - 45367" kodunu at


# -------------------------------------------------------------- aciklama metni
def build_caption(p):
    title = clean_title(p)
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    lines = [f"✨ {title}"]
    if price and sale and sale < price and env("SHOW_DISCOUNT", "1") == "0":
        lines.append(f"💰 {tl(sale)} TL")
    elif price and sale and sale < price:
        pct = round((price - sale) / price * 100)
        lines.append(f"🔥 %{pct} indirim: {tl(price)} TL yerine {tl(sale)} TL")
    elif price:
        lines.append(f"💰 {tl(price)} TL")
    desc = clean_text(p.get("description", ""), 280) if env("INCLUDE_DESC", "0") == "1" else ""
    if desc and desc.lower() != title.lower():
        lines += ["", desc]
    cta = env("CTA_TEXT", "Satın almak için profildeki linke tıklayın 👆")
    lines += ["", f"🛍️ {cta}"]
    tags = env("HASHTAGS", "#relaxmode")
    lines += ["", tags]
    return "\n".join(lines)[:2200]


# ---------------------------------------------------------- Instagram paylasim
def wait_ready(container_id, token):
    for _ in range(30):
        st = graph("GET", container_id, {"fields": "status_code", "access_token": token})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram gorseli isleyemedi (durum: {code})")
        time.sleep(4)
    raise RuntimeError("Instagram gorseli zamaninda hazirlamadi")


def publish(ig_user, token, image_url, caption=None, story=False):
    params = {"image_url": image_url, "access_token": token}
    if story:
        params["media_type"] = "STORIES"
    else:
        params["caption"] = caption
    container = graph("POST", f"{ig_user}/media", params)["id"]
    wait_ready(container, token)
    return graph("POST", f"{ig_user}/media_publish",
                 {"creation_id": container, "access_token": token})["id"]


# ------------------------------------------------------------------------ ana
def detect_mode():
    """MODE (elle calistirma) yoksa, zamanlamadan anlar:
    dakikasi 1 olan zamanlama (ornek "1 7-21 * * *") story, digerleri post."""
    mode = env("MODE", "").lower()
    if mode in ("post", "story"):
        return mode
    sched = env("SCHEDULE", "")
    if sched and sched.split()[0] == "1":
        return "story"
    return "post"


def main():
    feed_url = env("FEED_URL", required=True)
    dry = env("DRY_RUN", "0") == "1"
    mode = detect_mode()
    ig_user = token = None
    if not dry:
        ig_user = env("IG_USER_ID", required=True)
        token = env("ACCESS_TOKEN", required=True)
    per_run = 1 if mode == "story" else int(env("POSTS_PER_RUN", "1"))
    also_story = mode == "post" and env("POST_STORY", "0") == "1"
    print(f"Calisma turu: {'STORY' if mode == 'story' else 'POST'}" + (" (test)" if dry else ""))

    print(f"XML indiriliyor: {feed_url}")
    products = parse_feed(http_get(feed_url, timeout=120))
    print(f"{len(products)} urun satiri okundu.")
    if not products:
        sys.exit("HATA: XML'de urun bulunamadi. Linkin Facebook/Meta urun XML'i oldugunu kontrol edin.")

    state = load_state()
    load_site_categories(state, products)
    state["categories"] = category_list(products)
    if dry:
        state["preview"] = []
    k = KEYS[mode]
    done = 0
    for attempt in range(2):
        candidates = pick_candidates(products, state, mode)
        print(f"Paylasilabilecek aday urun grubu: {len(candidates)}")
        done = post_from(candidates, state, mode, per_run, dry, also_story, ig_user, token)
        if done or dry or not state.get(k["posted"]):
            break
        print("Kalan urunlerde uygun gorsel yok; liste sifirlaniyor ve basa donuluyor.")
        state[k["posted"]] = []

    save_state(state)
    if done == 0:
        sys.exit("HATA: Paylasilabilecek uygun urun bulunamadi (gorsel formati/orani loglarda).")
    print(f"Bitti: {done} urun islendi.")


def post_from(candidates, state, mode, per_run, dry, also_story, ig_user, token):
    k = KEYS[mode]
    done = 0
    for p in candidates:
        if done >= per_run:
            break
        image = choose_story_image(p) if mode == "story" else choose_image(p)
        if not image:
            state.setdefault(k["skipped"], {})[group_key(p)] = "uygun gorsel yok"
            continue

        caption = build_caption(p) if mode == "post" else ""
        print(f"\n================ SECILEN URUN ({mode.upper()}) ================")
        print(f"Kod: {p['id']}  |  Gorsel: {image}\n")
        print(caption or clean_title(p))
        print("==============================================\n")

        info = {
            "type": mode, "id": p["id"], "title": p.get("title", ""), "image": image,
            "category": " > ".join(cat_parts(p)),
            "link": p.get("link", ""), "caption": caption,
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if dry:
            print("DRY_RUN acik: paylasim yapilmadi.")
            state.setdefault("preview", []).append(info)
            done += 1
            continue

        if mode == "story":
            media_id = publish(ig_user, token, image, story=True)
            print(f"Story paylasildi. Medya kimligi: {media_id}")
        else:
            media_id = publish(ig_user, token, image, caption=caption)
            print(f"Post paylasildi. Medya kimligi: {media_id}")
            if also_story:
                try:
                    simg = choose_story_image(p) or image
                    sid = publish(ig_user, token, simg, story=True)
                    print(f"Story paylasildi. Medya kimligi: {sid}")
                except RuntimeError as e:
                    print(f"Story paylasilamadi (post yine de paylasildi): {e}")

        state.setdefault(k["posted"], []).append(group_key(p))
        info["media_id"] = media_id
        state.setdefault("history", []).append(info)
        done += 1
    return done


if __name__ == "__main__":
    main()
