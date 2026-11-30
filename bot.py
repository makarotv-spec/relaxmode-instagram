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
  PRICE_BADGE     : "0" ise story'lere fiyat etiketi eklenmez (vars. 1). Repo herkese acik olmali.
  STORY_NOTE      : Fiyatin altindaki yazi (vars. "Ürün profildeki linkte")
  SHOW_CODE       : "0" ise urun kodu yazilmaz (vars. 1)
  BRAND_COLOR     : Fiyat ve rozet rengi (vars. #C8102E)
  SHOW_FABRIC     : "0" ise post aciklamasina kumas bilgisi eklenmez (vars. 1)
  SHOW_POST_CODE  : "0" ise post aciklamasina urun kodu eklenmez (vars. 1)
  OPENERS         : Postun basina rastgele eklenecek acilis cumleleri, her satira bir tane.
                    Bos ise varsayilan cumleler kullanilir; "-" yazilirsa acilis cumlesi eklenmez.
  AUTO_TAGS       : "0" ise kategoriden otomatik hashtag uretilmez (vars. 1)
  CATEGORY_TAGS   : Kategoriye ozel hashtag'ler (JSON): {"Kadın > Elbise": "#elbise #kadınelbise"}
  MIN_WIDTH       : Paylasilacak kaynak gorselin en az genisligi, piksel (vars. 720).
                    Daha kucuk gorseller bulanik gorunecegi icin hic paylasilmaz.
  STORY_CATEGORIES: Story'lerin secilecegi kategoriler, "||" ile ayrilmis
                    (ornek "Kadın > Elbise||Erkek"). Bos ise tum urunler.
  POST_CATEGORIES : Ayni sekilde postlar icin (bos ise tum urunler)
  POST_PLAN, POST_TODAY : Postlar icin haftalik plan ve sadece bugun secimi (story ile ayni bicim)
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


STORY_BASE = {}   # urun id -> fiyat etiketsiz gorsel (panelde yedek olarak gosterilir)


def choose_story_image(p):
    src, size = sharp_source(p)
    if not src:
        print(f"  - {p['id']} yeterince net gorsel yok (en az {min_width()} px genislik gerekli); urun atlandi")
        return None
    print(f"  + {p['id']} kaynak gorsel {size[0]}x{size[1]}: {src}")
    base_url = src
    if env("IMAGE_FIX", "1") == "1":
        fixed = story_image_url(src)
        if is_jpeg(fixed):
            base_url = fixed
        else:
            print(f"  - {p['id']} story gorseli 9:16'ya cevrilemedi, orijinal kullaniliyor")
    STORY_BASE[p["id"]] = base_url
    if env("PRICE_BADGE", "1") == "1":
        badged = story_with_badge(p, base_url, src)
        if badged:
            return badged
    return base_url


# ------------------------------------------------------ story fiyat etiketi
FONT_URLS = {
    "bold": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Bold.ttf",
    "medium": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Medium.ttf",
}
FONT_DIR = os.path.join(os.path.expanduser("~"), ".cache", "rm-fonts")


def pil():
    """Pillow'u (gorsel isleme) yukler; yoksa kurar."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        import subprocess
        print("Pillow kuruluyor...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "Pillow"], check=True)
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    return Image, ImageDraw, ImageFont, ImageOps


def font(kind, size):
    _, _, ImageFont, _ = pil()
    path = os.path.join(FONT_DIR, os.path.basename(FONT_URLS[kind]))
    if not os.path.exists(path):
        for local in (f"/usr/share/fonts/truetype/google-fonts/{os.path.basename(FONT_URLS[kind])}",):
            if os.path.exists(local):
                path = local
                break
        else:
            try:
                os.makedirs(FONT_DIR, exist_ok=True)
                with open(path, "wb") as f:
                    f.write(http_get(FONT_URLS[kind], timeout=60))
            except Exception as e:
                print(f"UYARI: yazi tipi indirilemedi ({e}); yedek yazi tipi kullaniliyor.")
                for fb in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                           "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
                    if os.path.exists(fb):
                        return ImageFont.truetype(fb, size)
                return ImageFont.load_default(size)
    return ImageFont.truetype(path, size)


def hex_rgb(h, default=(200, 16, 46)):
    h = (h or "").strip().lstrip("#")
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else default
    except ValueError:
        return default


def product_code(p):
    m = re.search(r"-+\s*([A-Za-z]*\d[\w-]*)\s*$", clean_text(p.get("title", ""), 200))
    return m.group(1) if m else ""


def render_story(base_bytes, p):
    """1080x1920 story gorselinin uzerine fiyat kutusu ve indirim rozeti cizer; JPEG bytes dondurur."""
    import io
    Image, ImageDraw, _, ImageOps = pil()
    img = Image.open(io.BytesIO(base_bytes)).convert("RGB")
    if img.size != (1080, 1920):
        img = ImageOps.fit(img, (1080, 1920), centering=(0.5, 0.4))
    W, H = img.size
    brand = hex_rgb(env("BRAND_COLOR", "#C8102E"))
    ink, grey = (34, 30, 28), (128, 122, 118)

    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    discounted = bool(price and sale and sale < price)
    final = sale if discounted else price
    note = env("STORY_NOTE", "Ürün profildeki linkte")
    code = product_code(p) if env("SHOW_CODE", "1") == "1" else ""
    note_line = " · ".join(x for x in (note, f"Ürün kodu: {code}" if code else "") if x)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    f_old, f_new, f_note = font("medium", 52), font("bold", 104), font("medium", 34)
    old_txt = f"{tl(price)} TL" if discounted else ""
    new_txt = f"{tl(final)} TL" if final else ""

    # kutu olculeri (Instagram'in alt cubugu ve cevap alaninin ustunde kalir)
    pad_x, pad_top, gap = 56, 40, 6
    old_h = (f_old.getbbox("0")[3] + 8) if old_txt else 0
    new_h = f_new.getbbox("0")[3] + 10 if new_txt else 0
    note_h = (f_note.getbbox("Üg")[3] + 18) if note_line else 0
    box_w = 880
    box_h = pad_top + old_h + gap + new_h + note_h + 40
    x0 = (W - box_w) // 2
    y1 = H - 260
    y0 = y1 - box_h
    d.rounded_rectangle((x0 + 6, y0 + 10, x0 + box_w + 6, y1 + 10), 44, fill=(0, 0, 0, 40))   # golge
    d.rounded_rectangle((x0, y0, x0 + box_w, y1), 44, fill=(255, 255, 255, 240))

    y = y0 + pad_top
    if old_txt:
        d.text((x0 + pad_x, y), old_txt, font=f_old, fill=grey)
        bb = d.textbbox((x0 + pad_x, y), old_txt, font=f_old)
        mid = (bb[1] + bb[3]) // 2 + 2
        d.line((bb[0] - 4, mid, bb[2] + 4, mid), fill=brand + (255,), width=5)
        y += old_h + gap
    if new_txt:
        d.text((x0 + pad_x - 4, y - 14), new_txt, font=f_new, fill=brand)
        y += new_h
    if note_line:
        while d.textlength(note_line, font=f_note) > box_w - 2 * pad_x and len(note_line) > 10:
            note_line = note_line[:-2].rstrip() + "…"
        d.line((x0 + pad_x, y + 2, x0 + box_w - pad_x, y + 2), fill=(230, 224, 218, 255), width=2)
        d.text((x0 + pad_x, y + 16), note_line, font=f_note, fill=ink)

    # indirim rozeti (kutunun sag ust kosesine tasan daire)
    if discounted:
        pct = round((price - sale) / price * 100)
        r = 118
        cx, cy = x0 + box_w - 70, y0 - 40
        d.ellipse((cx - r + 4, cy - r + 8, cx + r + 4, cy + r + 8), fill=(0, 0, 0, 50))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=brand + (255,))
        d.ellipse((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), outline=(255, 255, 255, 170), width=3)
        f_pct, f_lbl = font("bold", 78 if pct < 100 else 64), font("bold", 28)
        t = f"%{pct}"
        d.text((cx, cy - 14), t, font=f_pct, fill="white", anchor="mm")
        d.text((cx, cy + 50), "İNDİRİM", font=f_lbl, fill="white", anchor="mm")

    out = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=92, optimize=True)
    return buf.getvalue()


def host_image(data, name):
    """Gorseli reponun 'images' dalina koyar ve herkese acik linkini dondurur.
    Instagram gorseli bu linkten indirir. Repo herkese acik olmali.
    Dal her seferinde sadece son gorselle yeniden yazilir; repo buyumez."""
    import shutil
    import subprocess
    import tempfile
    repo = os.environ.get("GITHUB_REPOSITORY")
    root = os.path.dirname(os.path.abspath(__file__))
    if not repo or not os.path.isdir(os.path.join(root, ".git")):
        print("UYARI: GitHub disinda calisiyor; fiyat etiketli gorsel yayinlanamadi.")
        return None
    tmp = tempfile.mkdtemp(prefix="rm-img-")
    shutil.rmtree(tmp)

    def git(*args, cwd=root):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    try:
        git("worktree", "add", "--detach", tmp, "HEAD")
        git("checkout", "--orphan", "rm-images-tmp", cwd=tmp)
        git("rm", "-rf", "-q", ".", cwd=tmp)
        with open(os.path.join(tmp, name), "wb") as f:
            f.write(data)
        git("add", name, cwd=tmp)
        git("-c", "user.name=instagram-bot", "-c", "user.email=bot@users.noreply.github.com",
            "commit", "-q", "-m", "story gorseli", cwd=tmp)
        git("push", "-f", "-q", "origin", "rm-images-tmp:images", cwd=tmp)
    except subprocess.CalledProcessError as e:
        print(f"UYARI: gorsel yayinlanamadi: {(e.stderr or e.stdout or '').strip()[:300]}")
        return None
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", tmp], cwd=root, capture_output=True)
        subprocess.run(["git", "branch", "-D", "rm-images-tmp"], cwd=root, capture_output=True)

    url = f"https://raw.githubusercontent.com/{repo}/images/{urllib.parse.quote(name)}"
    for _ in range(18):                      # en fazla ~90 sn: link erisilebilir olana kadar bekle
        try:
            if http_get(url, max_bytes=4, timeout=20)[:2] == b"\xff\xd8":
                return url
        except urllib.error.HTTPError as e:
            if e.code == 404 and _ == 3:
                print("UYARI: gorsel linki acilmiyor (404). Repo herkese acik (Public) olmali: "
                      "Settings > General > Danger Zone > Change visibility.")
        except Exception:
            pass
        time.sleep(5)
    print("UYARI: yayinlanan gorsele ulasilamadi; fiyat etiketsiz gorsel kullanilacak.")
    return None


def story_with_badge(p, base_url, src):
    """Story gorselini indirip fiyat etiketini ekler ve yayinlar. Olmazsa None."""
    try:
        try:
            base = http_get(base_url, timeout=60)
        except Exception:
            base = http_get(src, timeout=60)
        data = render_story(base, p)
    except Exception as e:
        print(f"UYARI: fiyat etiketi eklenemedi ({e}); etiketsiz gorsel kullanilacak.")
        return None
    name = f"story-{re.sub(r'[^A-Za-z0-9_-]', '', str(p['id']))}-{int(time.time())}.jpg"
    url = host_image(data, name)
    if url:
        print(f"  + fiyat etiketli story gorseli hazir: {url}")
    return url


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
    """Oncelik: sadece bugun icin secim > haftalik plan > sabit secim > tum urunler.
    Story ve post icin ayri: STORY_TODAY/STORY_PLAN ve POST_TODAY/POST_PLAN."""
    prefix = "STORY" if mode == "story" else "POST"
    day = story_day()
    today = _json_var(f"{prefix}_TODAY")
    if today and today.get("date") == day.date().isoformat():
        print("Kategori kaynagi: sadece bugun icin yapilan secim")
        return [c for c in today.get("cats", []) if c]
    plan = _json_var(f"{prefix}_PLAN") or {}
    cats = [c for c in plan.get(str(day.isoweekday()), []) if c]
    if cats:
        print("Kategori kaynagi: haftalik plan")
        return cats
    raw = env(f"{prefix}_CATEGORIES", "")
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
    title = re.sub(r"^Erkak\b", "Erkek", title)                  # sitedeki yazim hatasi
    return re.sub(r"\s*-+\s*[A-Za-z]*\d[\w-]*\s*$", "", title)   # "... - 45367" kodunu at


# -------------------------------------------------------------- aciklama metni
FABRIC_STOP = r"(?:ürün|urun|model|yıkama|yikama|ölçü|olcu|beden|kalıp|kalip|not|bakım|bakim|boy|renk)\b[^:\n]{0,30}:"


def html_lines(s):
    s = re.sub(r"(?i)<\s*(br|/p|/div|/li|/h\d|/tr)\b[^>]*>", "\n", s or "")
    s = html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")
    return [re.sub(r"[ \t]+", " ", x).strip() for x in s.split("\n")]


def fabric(p):
    """Aciklamadaki 'Ürün Kumaş Özelliği: ...' bilgisini dondurur (yoksa bos)."""
    lines = [x for x in html_lines(p.get("description", "")) if x]
    label = re.compile(r"(?i)(?:ürün\s+)?kuma[şs]\s*(?:özelli[ğg]i|ozelligi|içeriği|icerigi|bilgisi)?\s*:\s*")
    for i, line in enumerate(lines):
        m = label.search(line)
        if not m:
            continue
        val = line[m.end():]
        if not val.strip() and i + 1 < len(lines):
            val = lines[i + 1]
        val = re.split(r"(?i)\s+(?=" + FABRIC_STOP + ")", val)[0]
        val = re.sub(r"%\s+(\d)", r"%\1", val).strip(" .;,-")
        if val:
            return val[:90]
    return ""


DEFAULT_OPENERS = [
    "Rahatlığın yeni adı 🤍",
    "Bu sezonun favorisi geldi ✨",
    "Evde de şık olmak mümkün 🏡",
    "Konforu sevenler için 🌿",
    "Gardırobunuza yakışacak yeni parça 💫",
    "Kaçırılmayacak fiyat, vazgeçilmeyecek rahatlık 🔥",
]
STATE_REF = {}   # build_caption'in son kullanilan cumleyi hatirlamasi icin


def pick_opener():
    raw = env("OPENERS", "")
    if raw.strip() == "-":
        return ""
    options = [x.strip() for x in raw.splitlines() if x.strip()] or DEFAULT_OPENERS
    state = STATE_REF.get("state")
    last = state.get("last_opener") if state is not None else None
    pool = [o for o in options if o != last] or options
    choice = random.choice(pool)
    if state is not None:
        state["last_opener"] = choice
    return choice


def tagify(text):
    t = tr_lower(text)
    t = re.sub(r"[^0-9a-zçğıöşü]+", "", t)
    return f"#{t}" if len(t) > 1 else ""


def category_tags(p):
    parts = cat_parts(p)
    tags = []
    try:
        custom = json.loads(env("CATEGORY_TAGS", "") or "{}")
        custom = {norm(k): v for k, v in custom.items()} if isinstance(custom, dict) else {}
    except json.JSONDecodeError:
        custom = {}
    found_custom = False
    for i in range(len(parts), 0, -1):                 # en ozel kategoriden genele
        v = custom.get(norm(" > ".join(parts[:i])))
        if v:
            tags += v.split()
            found_custom = True
    if not found_custom and env("AUTO_TAGS", "1") == "1" and parts:
        leaf = parts[-1]
        tags.append(tagify(leaf))
        if len(parts) > 1:
            tags.append(tagify(parts[0] + leaf))      # #kadınelbise
            tags.append(tagify(parts[0] + "modası" if parts[0] in ("Kadın", "Erkek") else parts[0]))
    return [t if t.startswith("#") else "#" + t for t in tags if t]


def build_caption(p):
    title = clean_title(p)
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    opener = pick_opener()
    lines = ([opener, ""] if opener else []) + [f"✨ {title}"]
    if price and sale and sale < price and env("SHOW_DISCOUNT", "1") == "0":
        lines.append(f"💰 {tl(sale)} TL")
    elif price and sale and sale < price:
        pct = round((price - sale) / price * 100)
        lines.append(f"🔥 %{pct} indirim: {tl(price)} TL yerine {tl(sale)} TL")
    elif price:
        lines.append(f"💰 {tl(price)} TL")
    fab = fabric(p) if env("SHOW_FABRIC", "1") == "1" else ""
    if fab:
        lines.append(f"🧵 Ürün Kumaş Özelliği: {fab}")
    code = product_code(p) if env("SHOW_POST_CODE", "1") == "1" else ""
    if code:
        lines.append(f"🏷️ Ürün kodu: {code}")
    desc = clean_text(p.get("description", ""), 280) if env("INCLUDE_DESC", "0") == "1" else ""
    if desc and desc.lower() != title.lower():
        lines += ["", desc]
    cta = env("CTA_TEXT", "Satın almak için profildeki linke tıklayın 👆")
    lines += ["", f"🛍️ {cta}"]
    seen, tags = set(), []
    for t in env("HASHTAGS", "#relaxmode").split() + category_tags(p):
        t = t if t.startswith("#") else "#" + t
        if tr_lower(t) not in seen and len(tags) < 30:          # Instagram en fazla 30 hashtag
            seen.add(tr_lower(t))
            tags.append(t)
    lines += ["", " ".join(tags)]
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
    STATE_REF["state"] = state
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
            "thumb": STORY_BASE.get(p["id"], image) if mode == "story" else image,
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
