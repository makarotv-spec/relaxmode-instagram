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
  POST_STORY      : "1" ise ayni gorseli story olarak da atar
  HASHTAGS        : Aciklamanin sonuna eklenecek etiketler
  CTA_TEXT        : Cagri cumlesi (vars. "Satin almak icin profildeki linke tiklayin")
  DRY_RUN         : "1" ise paylasmaz, sadece secilen urunu ve aciklamayi yazar
  GRAPH_VERSION   : Graph API surumu (vars. v25.0)
  SHOW_DISCOUNT   : "0" ise indirim yuzdesi yazilmaz, sadece fiyat yazilir (vars. 1)
  INCLUDE_DESC    : "1" ise urun aciklamasinin ilk kismi da eklenir (vars. 0)
  IMAGE_FIX       : "0" ise uygun olmayan gorseller duzeltilmez, atlanir (vars. 1)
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
from datetime import datetime, timezone

STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posted.json")
GRAPH_VERSION = os.environ.get("GRAPH_VERSION", "v25.0")
GRAPH = f"https://graph.facebook.com/{GRAPH_VERSION}"
UA = "Mozilla/5.0 (RelaxModeInstaBot)"


# ----------------------------------------------------------------- yardimcilar
def env(name, default=None, required=False):
    val = os.environ.get(name, "").strip()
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
    ratio = w / h
    if ratio < 0.8 or ratio > 1.91:
        return False, f"orani uygun degil ({w}x{h}); 4:5 ile 1.91:1 arasinda olmali"
    return True, f"{w}x{h}"


def fixed_image_url(url):
    """Gorseli beyaz kenarlarla 1080x1350 (4:5) JPEG'e ceviren ucretsiz,
    hesap gerektirmeyen gorsel servisi (wsrv.nl) uzerinden yeni link uretir.
    Urunun tamami gorunur, kirpilmaz."""
    q = urllib.parse.urlencode({
        "url": url, "w": 1080, "h": 1350, "fit": "contain",
        "cbg": "white", "output": "jpg", "q": 90,
    })
    return f"https://wsrv.nl/?{q}"


def choose_image(p):
    images = [i for i in p["_images"] if i][:5]
    for img in images:
        ok, info = usable_image(img)
        if ok:
            return img
        print(f"  - {p['id']} gorsel uygun degil: {info}")
    if env("IMAGE_FIX", "1") == "1" and images:
        fixed = fixed_image_url(images[0])
        ok, info = usable_image(fixed)
        if ok:
            print(f"  + {p['id']} gorseli 4:5 formatina cevrildi ({info})")
            return fixed
        print(f"  - {p['id']} gorsel duzeltilemedi: {info}")
    return None


# ---------------------------------------------------------------- urun secimi
def group_key(p):
    return p.get("item_group_id") or p["id"]


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"posted": [], "skipped": {}, "history": []}


def save_state(state):
    state["history"] = state.get("history", [])[-300:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def pick_candidates(products, state):
    """Her urun grubundan (bedenler/renkler) tek temsilci; stokta; paylasilmamis.
    Once indirimdekiler, sonra digerleri; her grup icinde rastgele sira."""
    groups = {}
    for p in products:
        if in_stock(p):
            groups.setdefault(group_key(p), p)
    posted = set(state.get("posted", []))
    skipped = state.get("skipped", {})
    pool = [p for k, p in groups.items() if k not in posted and k not in skipped]
    if not pool and groups:
        print("Tum urunler paylasildi; liste sifirlaniyor ve basa donuluyor.")
        state["posted"] = []
        pool = [p for k, p in groups.items() if k not in skipped]
    on_sale = [p for p in pool if is_on_sale(p)]
    regular = [p for p in pool if not is_on_sale(p)]
    random.shuffle(on_sale)
    random.shuffle(regular)
    return on_sale + regular


def is_on_sale(p):
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    return bool(price and sale and sale < price)


# -------------------------------------------------------------- aciklama metni
def build_caption(p):
    title = clean_text(p.get("title", ""), 120)
    title = re.sub(r"\s*-+\s*[A-Za-z]*\d[\w-]*\s*$", "", title)   # "... - 45367" kodunu at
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
def main():
    feed_url = env("FEED_URL", required=True)
    dry = env("DRY_RUN", "0") == "1"
    if not dry:
        ig_user = env("IG_USER_ID", required=True)
        token = env("ACCESS_TOKEN", required=True)
    per_run = int(env("POSTS_PER_RUN", "1"))
    story = env("POST_STORY", "0") == "1"

    print(f"XML indiriliyor: {feed_url}")
    products = parse_feed(http_get(feed_url, timeout=120))
    print(f"{len(products)} urun satiri okundu.")
    if not products:
        sys.exit("HATA: XML'de urun bulunamadi. Linkin Facebook/Meta urun XML'i oldugunu kontrol edin.")

    state = load_state()
    if dry:
        state["preview"] = []
    done = 0
    for attempt in range(2):
        candidates = pick_candidates(products, state)
        print(f"Paylasilabilecek aday urun grubu: {len(candidates)}")
        done = post_from(candidates, state, per_run, dry, story,
                         None if dry else ig_user, None if dry else token)
        if done or dry or not state.get("posted"):
            break
        print("Kalan urunlerde uygun gorsel yok; liste sifirlaniyor ve basa donuluyor.")
        state["posted"] = []

    save_state(state)
    if done == 0:
        sys.exit("HATA: Paylasilabilecek uygun urun bulunamadi (gorsel formati/orani loglarda).")
    print(f"Bitti: {done} urun islendi.")


def post_from(candidates, state, per_run, dry, story, ig_user, token):
    done = 0
    for p in candidates:
        if done >= per_run:
            break
        image = choose_image(p)
        if not image:
            state.setdefault("skipped", {})[group_key(p)] = "uygun gorsel yok"
            continue

        caption = build_caption(p)
        print("\n================ SECILEN URUN ================")
        print(f"Kod: {p['id']}  |  Gorsel: {image}\n")
        print(caption)
        print("==============================================\n")

        info = {
            "id": p["id"], "title": p.get("title", ""), "image": image,
            "link": p.get("link", ""), "caption": caption,
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if dry:
            print("DRY_RUN acik: paylasim yapilmadi.")
            state.setdefault("preview", []).append(info)
            done += 1
            continue

        media_id = publish(ig_user, token, image, caption=caption)
        print(f"Post paylasildi. Medya kimligi: {media_id}")
        if story:
            try:
                sid = publish(ig_user, token, image, story=True)
                print(f"Story paylasildi. Medya kimligi: {sid}")
            except RuntimeError as e:
                print(f"Story paylasilamadi (post yine de paylasildi): {e}")

        state.setdefault("posted", []).append(group_key(p))
        info["media_id"] = media_id
        state.setdefault("history", []).append(info)
        done += 1
    return done


if __name__ == "__main__":
    main()
