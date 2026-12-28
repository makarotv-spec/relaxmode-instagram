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
  CARD_OPACITY    : Story fiyat kutusunun beyaz zemin opakligi, % (vars. 55; 100 = tam beyaz)
  BRAND_COLOR     : Fiyat ve rozet rengi (vars. #99061E)
  SHOW_FABRIC     : "0" ise post aciklamasina kumas bilgisi eklenmez (vars. 1)
  SHOW_POST_CODE  : "0" ise post aciklamasina urun kodu eklenmez (vars. 1)
  OPENERS         : Postun basina rastgele eklenecek acilis cumleleri, her satira bir tane.
                    Bos ise varsayilan cumleler kullanilir; "-" yazilirsa acilis cumlesi eklenmez.
  CATEGORY_OPENERS: Kategoriye ozel acilis cumleleri (JSON): {"Kadın > Eşofman Altı": "cumle 1 | cumle 2"}
  AUTO_TAGS       : "0" ise kategoriden otomatik hashtag uretilmez (vars. 1)
  CATEGORY_TAGS   : Kategoriye ozel hashtag'ler (JSON): {"Kadın > Elbise": "#elbise #kadınelbise"}
  MIN_WIDTH       : Paylasilacak kaynak gorselin en az genisligi, piksel (vars. 600).
                    Daha kucuk gorseller bulanik gorunecegi icin hic paylasilmaz.
  STORY_CATEGORIES: Story'lerin secilecegi kategoriler, "||" ile ayrilmis
                    (ornek "Kadın > Elbise||Erkek"). Bos ise tum urunler.
  POST_CATEGORIES : Ayni sekilde postlar icin (bos ise tum urunler)
  REELS_COUNT     : Reels'te kac urun gosterilsin (2-6, vars. 4)
  REELS_TITLE     : Acilis basligi (vars. "YENİ FAVORİLERİN")
  REELS_SUBTITLE  : Basligin altindaki yazi (vars. "RELAX MODE")
  REELS_WORDS     : Kapanistan once tek tek belirecek kelimeler, | ile (vars. "RAHAT.|ŞIK.|SENİN.")
  REELS_NAMES     : "1" ise cekimlerde urun adi kucuk yazilir (vars. 0)
  REELS_SHOT      : Her cekimin suresi, saniye (vars. 2.5)
  REELS_QUESTION  : "0" ise Reels aciklamasinin sonuna soru eklenmez (vars. 1)
  REELS_QUESTIONS : Kendi sorulariniz, | ile ayrilmis
  REELS_EVERY_DAYS: Reels kac gunde bir paylasilsin (vars. 2). Elle baslatilan paylasimlar bu kurala bakmaz.
  REELS_STYLE_LIST: Kullanilacak kurgu stilleri, virgulle (vars. sinematik,editoryal,ritim,kolaj; secmeli: altyazi,yeni,detay)
  REELS_STYLE: Tek bir kurguyu sabitler (bos = otomatik doner)
  REELS_PRICE: 1 ise yeni kurgularda fiyat gorunur (vars. kapali)
  REELS_OPENERS   : Reels aciklamasinin acilis cumleleri (| ile ayrilmis)
  REELS_PLAN, REELS_TODAY : Reels icin haftalik plan ve sadece bugun secimi
  REELS_MUSIC     : "off" ise videolar sessiz olur. Varsayilan: program her video icin
                    kendi orijinal muzigini besteler (telif sorunu olmaz).
  music/          : Repoya "music" klasoru acip kendi telifsiz mp3'lerinizi koyarsaniz uretilen
                    muzik yerine onlardan biri rastgele kullanilir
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
            elif key == "additional_variant_attribute":
                # Ticimax: <label>Renk</label><value>SİYAH</value>
                lab = val = ""
                for sub in child:
                    if local(sub.tag) == "label":
                        lab = (sub.text or "").strip()
                    elif local(sub.tag) == "value":
                        val = (sub.text or "").strip()
                if lab and val and re.match(r"(?i)renk|colou?r", lab) and "variant_color" not in p:
                    p["variant_color"] = val
            elif text and key not in p:
                p[key] = text
        p["_images"] = [p.get("image_link")] + extra_images if p.get("image_link") else extra_images
        if p.get("color") and "variant_color" not in p:
            p["variant_color"] = p["color"]
        if p.get("id") and p["_images"]:
            products.append(p)
    # Ayni urunun birden fazla rengi varsa her renk ayri urun gibi paylasilir;
    # basliga renk eklenir (ör. "Kadın İçi Polarlı Yağmurluk · Siyah").
    colors = {}
    for p in products:
        if p.get("variant_color"):
            colors.setdefault(p.get("item_group_id") or p["id"], set()).add(p["variant_color"].upper())
    for p in products:
        g = p.get("item_group_id") or p["id"]
        if p.get("variant_color") and len(colors.get(g, ())) > 1:
            p["color_label"] = tr_title(p["variant_color"])
    # Ustu cizili fiyat / indirim yuzdesi gosterilmez: yalnizca satis fiyati kalir.
    if env("SHOW_OLD_PRICE", "0") != "1":
        for p in products:
            price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
            if price and sale and sale < price:
                p["price"], p["sale_price"] = p["sale_price"], ""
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


CART_CACHE = {}


def cart_discount(p):
    """Sitedeki 'SEPETTE %10 / %20 INDIRIM' kampanyasi.
    Ticimax temasindaki ozel kod: urunun Ozel Alan 3'u doluysa IndirimOrani3 (ör. 0.90),
    Ozel Alan 4'u doluysa IndirimOrani4 (ör. 0.80) sepette uygulanir. Bu bilgi XML'de yok,
    urun sayfasindan okunur. (oran, yuzde) ya da (None, 0) dondurur."""
    if env("CART_DISCOUNT", "1") != "1" or not p.get("link"):
        return None, 0
    link = p["link"]
    if link not in CART_CACHE:
        res = (None, 0)
        try:
            page = http_get(link, timeout=30).decode("utf-8", "replace")
            for n in ("4", "3"):           # %20 varsa o oncelikli
                m = re.search(r'<div id="divOzelAlan' + n + r'">\s*([^<{\s][^<{]*?)\s*</div>', page)
                if not m:
                    continue
                r = re.search(r"IndirimOrani" + n + r"\s*=\s*([0-9.]+)", page)
                rate = float(r.group(1)) if r else (0.9 if n == "3" else 0.8)
                if 0 < rate < 1:
                    res = (rate, round((1 - rate) * 100))
                    break
        except Exception as e:
            print(f"  - sepet indirimi okunamadi ({e})")
        CART_CACHE[link] = res
        if res[0]:
            print(f"  + sepette %{res[1]} indirim var: {clean_title(p)}")
    return CART_CACHE[link]


def price_info(p):
    """(liste fiyati, indirimli fiyat, sepet fiyati, sepet yuzdesi). Olmayan None/0."""
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    discounted = bool(price and sale and sale < price)
    now = sale if discounted else price
    rate, pct = cart_discount(p) if now else (None, 0)
    cart = round(now * rate, 2) if rate else None
    return (price if discounted else None), now, cart, pct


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
def jpeg_orientation(data):
    """JPEG icindeki EXIF 'dondur' bilgisi (1 = duz; 5-8 = 90 derece donuk). Bulunamazsa 1."""
    try:
        i = 2
        while i < len(data) - 4 and data[i] == 0xFF:
            marker, seg = data[i + 1], int.from_bytes(data[i + 2:i + 4], "big")
            if marker == 0xE1 and data[i + 4:i + 10] == b"Exif\x00\x00":
                t = i + 10
                le = data[t:t + 2] == b"II"
                bo = "little" if le else "big"
                ifd = t + int.from_bytes(data[t + 4:t + 8], bo)
                for k in range(int.from_bytes(data[ifd:ifd + 2], bo)):
                    e = ifd + 2 + k * 12
                    if int.from_bytes(data[e:e + 2], bo) == 0x0112:
                        return int.from_bytes(data[e + 8:e + 10], bo) or 1
                return 1
            if marker == 0xDA:
                break
            i += 2 + seg
    except Exception:
        pass
    return 1


def jpeg_size(data):
    """JPEG baslik bilgisinden (genislik, yukseklik) okur; EXIF ile 90 derece
    donuk kaydedilmis fotograflarda ekranda gorunen (dik) olculeri dondurur."""
    size = _jpeg_raw_size(data)
    if size and jpeg_orientation(data) in (5, 6, 7, 8):
        return size[1], size[0]
    return size


def _jpeg_raw_size(data):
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
        return int(env("MIN_WIDTH", "600"))
    except ValueError:
        return 600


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
    if jpeg_orientation(data) != 1 and "wsrv.nl" not in url:
        return False, "fotografta dondurme bilgisi var; Instagram yan gosterebilir, duzeltilecek"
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
        import importlib
        importlib.invalidate_caches()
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


def hex_rgb(h, default=(153, 6, 30)):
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
    Image, _, _, ImageOps = pil()
    img = upright(Image.open(io.BytesIO(base_bytes))).convert("RGB")
    if img.size != (1080, 1920):
        img = ImageOps.fit(img, (1080, 1920), centering=(0.5, 0.4))
    try:
        opacity = max(20, min(100, int(env("CARD_OPACITY", "55") or 55)))
    except ValueError:
        opacity = 55
    ov = price_overlay(p, fit=True, alpha=int(255 * opacity / 100))
    if opacity < 90:                                   # buzlu cam: kutunun arkasini bulaniklastir
        from PIL import ImageFilter, ImageDraw
        x0, y0, x1, y1 = CARD_BOX["box"]
        region = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(14))
        mask = Image.new("L", region.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, region.size[0] - 1, region.size[1] - 1), 44, fill=255)
        img = img.copy()
        img.paste(region, (x0, y0), mask)
    out = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=92, optimize=True)
    return buf.getvalue()


def upright(img):
    """Telefonla cekilip 'dondur' bilgisi (EXIF) dosyaya yazilmis fotograflari dik cevirir.
    Site bu bilgiye gore dik gosterir; Pillow ise kendiliginden uygulamaz."""
    try:
        from PIL import ImageOps
        return ImageOps.exif_transpose(img)
    except Exception:
        return img


def render_story_strip(src_bytes, p, show_price=True):
    """Urunu hic kapatmayan story: arka plan urunun bulanik hali, urun ortada tam gorunur,
    fiyat ve kod urunun ALTINDAKI bos serit uzerinde. Instagram'in ust (profil adi) ve alt
    (mesaj yaz) alanlarina yazi denk gelmez. JPEG bytes dondurur."""
    import io
    Image, ImageDraw, _, ImageOps = pil()
    from PIL import ImageFilter, ImageEnhance
    W, H = 1080, 1920
    brand = hex_rgb(env("BRAND_COLOR", "#99061E"))
    src = upright(Image.open(io.BytesIO(src_bytes))).convert("RGB")

    # arka plan: urunun kendisi, buyutulmus + bulanik + karartilmis (renkler uyumlu olur)
    bg = ImageOps.fit(src, (W // 4, H // 4), centering=(0.5, 0.45)).filter(ImageFilter.GaussianBlur(12))
    bg = ImageEnhance.Brightness(bg.resize((W, H), Image.BILINEAR)).enhance(0.42)
    canvas = bg.convert("RGBA")

    # urun: 120..1390 arasina sigdir (oran korunur, kirpilmaz)
    top, bot, maxw = 120, 1390, 1000
    sc = min(maxw / src.width, (bot - top) / src.height)
    pw, ph = int(src.width * sc), int(src.height * sc)
    prod = src.resize((pw, ph), Image.LANCZOS)
    px, py = (W - pw) // 2, top + ((bot - top) - ph) // 2
    rad = 28
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((px, py + 14, px + pw, py + ph + 14), rad, fill=(0, 0, 0, 120))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(18)))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), rad, fill=255)
    canvas.paste(prod, (px, py), mask)

    # alt serit: fiyat / kod
    d = ImageDraw.Draw(canvas)
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    discounted = bool(price and sale and sale < price)
    final = sale if discounted else price
    code = product_code(p) if env("SHOW_CODE", "1") == "1" else ""
    note = env("STORY_NOTE", "Ürün profildeki linkte")
    cx, y = W // 2, py + ph + 44
    white, soft = (255, 255, 255, 255), (235, 228, 224, 255)

    def center(txt, f, yy, fill):
        d.text((cx, yy), txt, font=f, fill=fill, anchor="mt")
        return d.textbbox((cx, yy), txt, font=f, anchor="mt")

    cart_price, cart_pct = (None, 0)
    if show_price and final:
        rate, cart_pct = cart_discount(p)
        cart_price = round(final * rate, 2) if rate else None
    if show_price and final and cart_price:
        f_old, f_pill = font("medium", 46), font("bold", 32)
        old_val = price if discounted else final
        old_txt = f"{tl(old_val)} TL"
        pills = []
        if discounted:
            pills.append(f"%{round((price - sale) / price * 100)} İNDİRİM")
        pills.append(f"SEPETTE +%{cart_pct}" if discounted else f"SEPETTE %{cart_pct} İNDİRİM")
        gap = 20
        ow = d.textlength(old_txt, font=f_old)
        pws = [d.textlength(t, font=f_pill) + 40 for t in pills]
        x = cx - (ow + gap + sum(pws) + gap * (len(pws) - 1)) / 2
        d.text((x, y + 4), old_txt, font=f_old, fill=soft)
        bb = d.textbbox((x, y + 4), old_txt, font=f_old)
        mid = (bb[1] + bb[3]) // 2 + 2
        d.line((bb[0] - 4, mid, bb[2] + 4, mid), fill=brand + (255,), width=5)
        px0 = x + ow + gap
        for t, w_ in zip(pills, pws):
            fill = brand + (255,) if t.startswith("%") or not discounted else (255, 255, 255, 255)
            txt_fill = white if fill != (255, 255, 255, 255) else brand + (255,)
            d.rounded_rectangle((px0, y, px0 + w_, y + 60), 30, fill=fill)
            d.text((px0 + w_ / 2, y + 30), t, font=f_pill, fill=txt_fill, anchor="mm")
            px0 += w_ + gap
        y += 76
        bb = center(f"{tl(cart_price)} TL", font("bold", 100), y - 8, white)
        y = bb[3] + 22
        line = " · ".join(x for x in (f"Ürün kodu: {code}" if code else "", note) if x)
        if line:
            center(line, font("medium", 32), y, soft)
    elif show_price and final:
        if discounted:
            pct = round((price - sale) / price * 100)
            f_old, f_pill = font("medium", 46), font("bold", 34)
            old_txt, pill_txt = f"{tl(price)} TL", f"%{pct} İNDİRİM"
            ow, pwid = d.textlength(old_txt, font=f_old), d.textlength(pill_txt, font=f_pill) + 44
            gap = 26
            x = cx - (ow + gap + pwid) / 2
            d.text((x, y + 4), old_txt, font=f_old, fill=soft)
            bb = d.textbbox((x, y + 4), old_txt, font=f_old)
            mid = (bb[1] + bb[3]) // 2 + 2
            d.line((bb[0] - 4, mid, bb[2] + 4, mid), fill=brand + (255,), width=5)
            px0 = x + ow + gap
            d.rounded_rectangle((px0, y, px0 + pwid, y + 62), 31, fill=brand + (255,))
            d.text((px0 + pwid / 2, y + 31), pill_txt, font=f_pill, fill=white, anchor="mm")
            y += 78
        bb = center(f"{tl(final)} TL", font("bold", 100), y - 8, white)
        y = bb[3] + 22
        line = " · ".join(x for x in (f"Ürün kodu: {code}" if code else "", note) if x)
        if line:
            center(line, font("medium", 32), y, soft)
    else:
        if code:
            bb = center(f"Ürün kodu: {code}", font("bold", 62), y, white)
            y = bb[3] + 22
        if note:
            center(note, font("medium", 38), y, soft)
    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, "JPEG", quality=92, optimize=True)
    return buf.getvalue()


CARD_BOX = {}     # son cizilen fiyat kutusunun konumu (buzlu cam efekti icin)


def price_overlay(p, W=1080, H=1920, title=False, bottom=260, box_w=880, left=None, fit=False, alpha=240):
    """Seffaf 1080x1920 katman: fiyat kutusu (+ istenirse urun adi) ve indirim rozeti."""
    Image, ImageDraw, _, _ = pil()
    brand = hex_rgb(env("BRAND_COLOR", "#99061E"))
    ink, grey = (34, 30, 28), (92, 86, 82)

    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    discounted = bool(price and sale and sale < price)
    final = sale if discounted else price
    note = env("STORY_NOTE", "Ürün profildeki linkte")
    code = product_code(p) if env("SHOW_CODE", "1") == "1" else ""
    note_line = " · ".join(x for x in (note, f"Ürün kodu: {code}" if code else "") if x)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    f_old, f_new, f_note = font("medium", 52), font("bold", 104), font("medium", 34)
    f_title = font("bold", 46)
    title_txt = clean_title(p) if title else ""
    old_txt = f"{tl(price)} TL" if discounted else ""
    new_txt = f"{tl(final)} TL" if final else ""

    # kutu olculeri (Instagram'in alt cubugu ve cevap alaninin ustunde kalir)
    pad_x, pad_top, gap = 56, 40, 6
    old_h = (f_old.getbbox("0")[3] + 8) if old_txt else 0
    new_h = f_new.getbbox("0")[3] + 10 if new_txt else 0
    note_h = (f_note.getbbox("Üg")[3] + 18) if note_line else 0
    title_lines = []
    if title_txt:
        words, cur = title_txt.split(), ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if d.textlength(t, font=f_title) <= box_w - 2 * pad_x - (150 if discounted else 0) or not cur:
                cur = t
            else:
                title_lines.append(cur)
                cur = w_
        title_lines.append(cur)
        title_lines = title_lines[:2]
    title_h = len(title_lines) * 58 + (10 if title_lines else 0)
    box_h = pad_top + title_h + old_h + gap + new_h + note_h + 40
    if fit:                                            # kutu, icindeki yazi kadar genis olsun
        need = max([d.textlength(old_txt, font=f_old) if old_txt else 0,
                    d.textlength(new_txt, font=f_new) if new_txt else 0,
                    d.textlength(note_line, font=f_note) if note_line else 0])
        box_w = int(min(box_w, max(need + 2 * pad_x + 10, 520)))
    x0 = (W - box_w) // 2 if left is None else left
    y1 = H - bottom
    y0 = y1 - box_h
    CARD_BOX.update(box=(x0, y0, x0 + box_w, y1))
    if alpha >= 200:
        d.rounded_rectangle((x0 + 6, y0 + 10, x0 + box_w + 6, y1 + 10), 44, fill=(0, 0, 0, 40))   # golge
    d.rounded_rectangle((x0, y0, x0 + box_w, y1), 44, fill=(255, 255, 255, alpha),
                        outline=(255, 255, 255, min(255, alpha + 70)), width=2)

    y = y0 + pad_top
    for tl_ in title_lines:
        d.text((x0 + pad_x, y), tl_, font=f_title, fill=ink)
        y += 58
    if title_lines:
        y += 10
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
    return overlay


def host_image(data, name):
    return host_files({name: data}).get(name)


def host_files(files):
    """Dosyalari reponun 'images' dalina koyar ve herkese acik linklerini dondurur ({ad: link}).
    Dal her seferinde sadece bu dosyalarla yeniden yazilir; repo buyumez."""
    out = {}
    if not files:
        return out
    first = next(iter(files))
    url = _host(files)
    if not url:
        return out
    base = url.rsplit("/", 1)[0]
    for name in files:
        out[name] = f"{base}/{urllib.parse.quote(name)}"
    return out


def _host(files):
    """Gorseli reponun 'images' dalina koyar ve herkese acik linkini dondurur.
    Instagram gorseli bu linkten indirir. Repo herkese acik olmali.
    Dal her seferinde sadece son gorselle yeniden yazilir; repo buyumez."""
    import shutil
    import subprocess
    import tempfile
    repo = os.environ.get("GITHUB_REPOSITORY")
    root = os.path.dirname(os.path.abspath(__file__))
    if not repo or not os.path.isdir(os.path.join(root, ".git")):
        print("UYARI: GitHub disinda calisiyor; dosya yayinlanamadi (sadece GitHub uzerinde calisir).")
        return None
    tmp = tempfile.mkdtemp(prefix="rm-img-")
    shutil.rmtree(tmp)

    def git(*args, cwd=root):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    try:
        git("worktree", "add", "--detach", tmp, "HEAD")
        git("checkout", "--orphan", "rm-images-tmp", cwd=tmp)
        git("rm", "-rf", "-q", ".", cwd=tmp)
        # Son Reels videolarini ve kapaklarini koru (panelde izlenebilsinler); story gorselleri her seferinde yenilenir
        try:
            git("fetch", "-q", "--depth=1", "origin", "images:refs/remotes/origin/images")
            names = git("ls-tree", "--name-only", "origin/images").stdout.split()
            keep = sorted([n for n in names if n.startswith("reels-")], reverse=True)[:6]
            for n in keep:
                if n not in files:
                    blob = subprocess.run(["git", "show", f"origin/images:{n}"], cwd=root,
                                          check=True, capture_output=True).stdout
                    with open(os.path.join(tmp, n), "wb") as f:
                        f.write(blob)
        except subprocess.CalledProcessError:
            pass                                         # dal henuz yoksa sorun degil
        for fname, data in files.items():
            with open(os.path.join(tmp, fname), "wb") as f:
                f.write(data)
        git("add", "-A", cwd=tmp)
        git("-c", "user.name=instagram-bot", "-c", "user.email=bot@users.noreply.github.com",
            "commit", "-q", "-m", "story gorseli", cwd=tmp)
        git("push", "-f", "-q", "origin", "rm-images-tmp:images", cwd=tmp)
    except subprocess.CalledProcessError as e:
        print(f"UYARI: gorsel yayinlanamadi: {(e.stderr or e.stdout or '').strip()[:300]}")
        return None
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", tmp], cwd=root, capture_output=True)
        subprocess.run(["git", "branch", "-D", "rm-images-tmp"], cwd=root, capture_output=True)

    name = next(iter(files))
    url = f"https://raw.githubusercontent.com/{repo}/images/{urllib.parse.quote(name)}"
    for _ in range(18):                      # en fazla ~90 sn: link erisilebilir olana kadar bekle
        try:
            if http_get(url, max_bytes=4, timeout=20):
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


def price_test_variant(day=None):
    """2 haftalik fiyat testi: STORY_TEST_START (YYYY-AA-GG) ayarliysa gun gun
    'fiyatli' / 'fiyatsiz' doner. Test yoksa ya da bittiyse None."""
    start = env("STORY_TEST_START", "").strip()
    if not start:
        return None
    try:
        d0 = datetime.fromisoformat(start).date()
    except ValueError:
        return None
    try:
        days = max(2, int(env("STORY_TEST_DAYS", "14") or 14))
    except ValueError:
        days = 14
    day = day or story_day().date()
    n = (day - d0).days
    if n < 0 or n >= days:
        return None
    return "fiyatli" if n % 2 == 0 else "fiyatsiz"


def story_shows_price():
    v = price_test_variant()
    if v:
        return v == "fiyatli"
    return env("STORY_PRICE", "1") == "1"


def story_with_badge(p, base_url, src):
    """Story gorselini indirip fiyat etiketini ekler ve yayinlar. Olmazsa None."""
    try:
        if env("STORY_LAYOUT", "serit") == "serit":
            data = render_story_strip(http_get(src, timeout=60), p, story_shows_price())
        else:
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


# ---------------------------------------------------------------- reels videosu
FPS = 30
RW, RH = 1080, 1920


def ffmpeg_exe():
    import shutil
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import subprocess
    print("ffmpeg kuruluyor...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"], check=True)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def image_print(data):
    """Gorselin kucuk gri parmak izi (ayni fotografin farkli boy/kopyalarini yakalar)."""
    import io
    Image = pil()[0]
    return Image.open(io.BytesIO(data)).convert("L").resize((16, 16), Image.BILINEAR).tobytes()


def same_image(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a) < 4


def sharp_sources(p, n=2):
    """Bulanik olmayacak kadar buyuk, birbirinden FARKLI ilk n kaynak gorsel."""
    need, out, names, prints = min_width(), [], set(), []
    for img in candidate_images(p, limit=8):
        if hires(img) in names:                      # ayni dosyanin diger boyu
            continue
        size = source_size(img)
        if not size or size[0] < need:
            continue
        try:
            fp = image_print(http_get(img, timeout=60))
        except Exception:
            continue
        names.add(hires(img))
        if any(same_image(fp, other) for other in prints):
            continue
        prints.append(fp)
        out.append(img)
        if len(out) >= n:
            break
    return out


def is_studio(src):
    """Duz beyaz fonlu urun cekimi mi? (ust koselere bakar)"""
    import io
    Image = pil()[0]
    try:
        img = Image.open(io.BytesIO(http_get(src, timeout=60))).convert("L").resize((40, 60))
    except Exception:
        return False
    return all(img.getpixel((x, y)) > 240 for x in (0, 1, 38, 39) for y in (0, 1, 2, 3))


def load_frame_image(src):
    """Kaynagi 1080x1920 (9:16) doldurulmus RGB goruntuye cevirir (wsrv akilli kirpma, olmazsa yerel kirpma)."""
    import io
    Image, _, _, ImageOps = pil()
    for url in (wsrv(src, RW, RH, "contain" if is_studio(src) else "cover"), src):
        try:
            img = upright(Image.open(io.BytesIO(http_get(url, timeout=60)))).convert("RGB")
            if img.size != (RW, RH):
                img = ImageOps.fit(img, (RW, RH), centering=(0.5, 0.4))
            return img
        except Exception as e:
            print(f"  - gorsel alinamadi ({e}): {url[:90]}")
    return None


def text_card(lines, bg=None, base=None, dim=0.55):
    """Acilis/kapanis karesi. lines: [(metin, yazi_tipi, boyut, renk)]"""
    Image, ImageDraw, _, _ = pil()
    from PIL import ImageEnhance
    if base is not None:
        img = ImageEnhance.Brightness(base).enhance(dim).convert("RGB")
    else:
        img = Image.new("RGB", (RW, RH), bg or (153, 6, 30))
    d = ImageDraw.Draw(img)
    fonts = [(t, font(k, sz), col) for t, k, sz, col in lines]
    heights = [f.getbbox("ÜĞg")[3] + 26 for _, f, _ in fonts]
    y = (RH - sum(heights)) // 2
    for (t, f, col), h in zip(fonts, heights):
        while d.textlength(t, font=f) > RW - 120 and len(t) > 4:
            t = t[:-2].rstrip() + "…"
        d.text((RW // 2, y + h // 2), t, font=f, fill=col, anchor="mm")
        y += h
    return img


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def motion(img, t, kind, amount=0.10):
    """Kamera hareketi: zin, zout, left, right, up, down."""
    Image = pil()[0]
    t = ease(t)
    if kind in ("zin", "zout"):
        z = 1 + amount * (t if kind == "zin" else 1 - t)
        w, h = int(RW / z), int(RH / z)
        x, y = (RW - w) // 2, int((RH - h) * 0.42)
    else:
        z = 1 + amount
        w, h = int(RW / z), int(RH / z)
        mx, my = RW - w, RH - h
        x, y = mx // 2, int(my * 0.42)
        if kind == "left":
            x = int(mx * (1 - t))
        elif kind == "right":
            x = int(mx * t)
        elif kind == "up":
            y = int(my * (1 - t))
        elif kind == "down":
            y = int(my * t)
    return img.crop((x, y, x + w, y + h)).resize((RW, RH), Image.BILINEAR)


def vignette_layer(strength=0.38):
    Image = pil()[0]
    g = Image.radial_gradient("L").resize((RW, RH))          # merkez 0, kenar 255
    alpha = g.point(lambda v: int(max(0, v - 90) * strength * 255 / 165))
    layer = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    layer.putalpha(alpha)
    return layer


def draw_text_layer(frame, items):
    """items: [(metin, yazi_tipi, boyut, renk, (x, y), anchor, opaklik 0-1, harf_araligi)]"""
    Image, ImageDraw, _, _ = pil()
    layer = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for txt, kind, size, col, (x, y), anchor, op, track in items:
        if op <= 0:
            continue
        f = font(kind, size)
        while size > 24 and d.textlength(txt, font=f) + track * max(len(txt) - 1, 0) > RW - 90:
            size = int(size * 0.92)                       # sigmayan yaziyi kucult
            f = font(kind, size)
        a = int(255 * max(0.0, min(1.0, op)))
        col = (col if isinstance(col, tuple) else (255, 255, 255))[:3] + (a,)
        if track:
            widths = [d.textlength(ch, font=f) for ch in txt]
            total = sum(widths) + track * (len(txt) - 1)
            cx = x - total / 2 if anchor[0] == "m" else (x - total if anchor[0] == "r" else x)
            for ch, w_ in zip(txt, widths):
                d.text((cx, y), ch, font=f, fill=col, anchor="l" + anchor[1])
                cx += w_ + track
        else:
            d.text((x, y), txt, font=f, fill=col, anchor=anchor)
    return Image.alpha_composite(frame.convert("RGBA"), layer).convert("RGB")


FANCY = ("circle", "wipe", "strips", "whip")   # yeni kurgularin uzun gecisleri


def fancy_transition(kind, a, out_fr, in_fr, brand):
    Image, ImageDraw, _, _ = pil()
    e = ease(a)
    if kind == "circle":                    # yeni sahne buyuyen bir dairenin icinden acilir
        r = int(e * RH * .66)
        cx, cy = RW // 2, int(RH * .45)
        mask = Image.new("L", (RW, RH), 0)
        ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        fr = out_fr.copy()
        fr.paste(in_fr, (0, 0), mask)
        if 0 < r:
            ImageDraw.Draw(fr).ellipse((cx - r, cy - r, cx + r, cy + r), outline=brand, width=18)
        return fr
    if kind == "wipe":                      # marka renginde egik perde gecer, arkasinda yeni sahne
        slant, band = 420, 520
        x = int(-band - slant + e * (RW + 2 * slant + band))
        mask = Image.new("L", (RW, RH), 0)
        ImageDraw.Draw(mask).polygon([(-10, -10), (x + slant, -10), (x, RH + 10), (-10, RH + 10)], fill=255)
        fr = out_fr.copy()
        fr.paste(in_fr, (0, 0), mask)
        d = ImageDraw.Draw(fr)
        d.polygon([(x + slant - band // 2, 0), (x + slant + band // 2, 0), (x + band // 2, RH), (x - band // 2, RH)], fill=brand)
        d.line([(x + slant + band // 2 + 45, 0), (x + band // 2 + 45, RH)], fill=brand, width=22)
        return fr
    if kind == "strips":                    # dikey seritler sirayla yukaridan/asagidan gelir
        n, fr = 6, out_fr.copy()
        w = RW // n
        for k in range(n):
            q = ease((a - k * .08) / .6)
            y = int((1 - q) * RH) * (1 if k % 2 == 0 else -1)
            if q > 0:
                fr.paste(in_fr.crop((k * w, 0, (k + 1) * w, RH)), (k * w, y))
        return fr
    # whip: hizli yatay savurma + hareket bulanikligi
    fr = Image.new("RGB", (RW, RH))
    off = int(RW * e)
    fr.paste(out_fr, (-off, 0))
    fr.paste(in_fr, (RW - off, 0))
    blur = int(1 + 34 * max(0.0, 1 - abs(e - .5) * 2))
    if blur > 1:
        fr = fr.resize((RW // blur, RH), Image.BILINEAR).resize((RW, RH), Image.BILINEAR)
    return fr


def transition(kind, a, out_fr, in_fr, brand=(153, 6, 30)):
    Image = pil()[0]
    if kind in FANCY:
        return fancy_transition(kind, max(0.0, min(1.0, a)), out_fr, in_fr, brand)
    a = ease(a)
    if kind == "slide":
        fr = Image.new("RGB", (RW, RH))
        off = int(RW * a)
        fr.paste(out_fr, (-off, 0))
        fr.paste(in_fr, (RW - off, 0))
        return fr
    if kind == "flash":
        white = Image.new("RGB", (RW, RH), (255, 255, 255))
        return Image.blend(out_fr, white, a * 2) if a < 0.5 else Image.blend(white, in_fr, (a - 0.5) * 2)
    if kind == "zoom":
        z = 1 + 0.25 * a
        w, h = int(RW / z), int(RH / z)
        big = out_fr.crop(((RW - w) // 2, (RH - h) // 2, (RW + w) // 2, (RH + h) // 2)).resize((RW, RH), Image.BILINEAR)
        return Image.blend(big, in_fr, a)
    if kind == "fade":
        return Image.blend(out_fr, in_fr, a)
    return out_fr if a < 0.5 else in_fr                       # "cut"


# ------------------------------------------------- orijinal muzik (telifsiz)
def np_lib():
    try:
        import numpy  # noqa: F401
    except ImportError:
        import subprocess
        print("numpy kuruluyor...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "numpy"], check=True)
        import importlib
        importlib.invalidate_caches()
    import numpy
    return numpy


MUSIC_FEEL = {
    #            drums   hats     bass     arp    swing  pad
    "sinematik": dict(kick="half", hats="soft", bass="long", arp=0.35, swing=0.0, pad=1.0),
    "editoryal": dict(kick="lofi", hats="swing", bass="pluck", arp=0.5, swing=0.18, pad=0.85),
    "ritim":     dict(kick="four", hats="16", bass="octave", arp=0.7, swing=0.0, pad=0.6),
    "kolaj":     dict(kick="pop", hats="8", bass="pluck", arp=0.6, swing=0.0, pad=0.8),
    "altyazi":   dict(kick="pop", hats="8", bass="pluck", arp=0.55, swing=0.08, pad=0.7),
    "yeni":      dict(kick="four", hats="8", bass="octave", arp=0.6, swing=0.0, pad=0.75),
    "detay":     dict(kick="half", hats="soft", bass="long", arp=0.4, swing=0.1, pad=1.0),
}


def generate_music(total, style, bpm, seed=None):
    """Programin kendi besteledigi kisa arka plan muzigi (WAV dosya yolu).
    Her seferinde farkli ton, akor dizisi ve melodi; hicbir sarkiyla eslesmez."""
    import tempfile
    import wave
    np = np_lib()
    rng = np.random.default_rng(seed)
    sr = 44100
    n = int((total + 0.5) * sr)
    t_all = np.arange(n) / sr
    feel = MUSIC_FEEL.get(style, MUSIC_FEEL["sinematik"])
    beat = 60.0 / bpm
    bar = beat * 4

    def hz(m):
        return 440.0 * 2 ** ((m - 69) / 12)

    root = int(rng.choice([55, 57, 58, 60, 62, 63]))
    minor = bool(rng.random() < 0.55)
    scale = [0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11]
    progs = ([[0, 5, 2, 6], [0, 3, 6, 5], [0, 6, 5, 6], [0, 5, 3, 4]] if minor
             else [[0, 4, 5, 3], [0, 5, 3, 4], [3, 4, 0, 0], [0, 3, 4, 3]])
    prog = progs[int(rng.integers(len(progs)))]

    def chord(deg):
        notes = []
        for k in (0, 2, 4, 6):
            idx = deg + k
            notes.append(root + scale[idx % 7] + 12 * (idx // 7))
        return notes

    mix_l = np.zeros(n)
    mix_r = np.zeros(n)

    def add(sig, start, gain=1.0, pan=0.0):
        i0 = int(start * sr)
        if i0 >= n:
            return
        sig = sig[: n - i0] * gain
        mix_l[i0:i0 + len(sig)] += sig * (1 - max(0, pan))
        mix_r[i0:i0 + len(sig)] += sig * (1 + min(0, pan))

    def tone(freq, dur, harmonics=4, decay=None, attack=0.01, detune=0.0):
        m = int(dur * sr)
        tt = np.arange(m) / sr
        s = np.zeros(m)
        for h in range(1, harmonics + 1):
            s += np.sin(2 * np.pi * freq * h * (1 + detune) * tt + rng.random() * 6.28) / h ** 1.6
        env = np.minimum(1, tt / max(attack, 1e-3))
        if decay:
            env *= np.exp(-tt / decay)
        else:
            rel = min(0.3, dur * 0.4)
            env *= np.clip((dur - tt) / rel, 0, 1)
        return s * env

    # akor yuzeyi (pad)
    nbars = int(np.ceil(total / bar)) + 1
    for b in range(nbars):
        notes = chord(prog[b % 4])
        for j, m in enumerate(notes):
            sig = tone(hz(m), bar + 0.25, harmonics=5, attack=0.25, detune=0.002 * (j - 1.5))
            add(sig, b * bar, 0.055 * feel["pad"], pan=(-0.35 if j % 2 else 0.35))
    # bas
    for b in range(nbars):
        r = chord(prog[b % 4])[0] - 12
        if feel["bass"] == "long":
            add(tone(hz(r), bar, harmonics=3, attack=0.05), b * bar, 0.20)
        else:
            for k in range(4 if feel["bass"] == "pluck" else 8):
                step = beat if feel["bass"] == "pluck" else beat / 2
                m = r + (12 if feel["bass"] == "octave" and k % 2 else 0)
                add(tone(hz(m), step * 0.95, harmonics=3, decay=0.22), b * bar + k * step, 0.22)
    # davul
    def kick():
        m = int(0.35 * sr)
        tt = np.arange(m) / sr
        f = 45 + 95 * np.exp(-tt * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 9)

    def noise_hit(dur, bright=True, decay=0.05):
        m = int(dur * sr)
        tt = np.arange(m) / sr
        nz = rng.standard_normal(m)
        if bright:
            nz = np.diff(np.concatenate([[0], nz]))
        return nz * np.exp(-tt / decay)

    nbeats = int(total / beat) + 2
    start_drums = bar if feel["kick"] == "half" else 0.0
    for k in range(nbeats):
        tb = k * beat
        if tb < start_drums:
            continue
        pos = k % 4
        kp = {"four": True, "pop": pos in (0, 2) or (pos == 3 and k % 8 == 7),
              "half": pos == 0, "lofi": pos in (0, 2)}[feel["kick"]]
        if kp:
            add(kick(), tb, 0.55 if feel["kick"] != "half" else 0.4)
        if pos in (1, 3) and feel["kick"] != "half":
            add(noise_hit(0.18, bright=False, decay=0.06), tb, 0.16)
        div = {"16": 4, "8": 2, "swing": 2, "soft": 2}[feel["hats"]]
        for d in range(div):
            off = d * beat / div
            if feel["hats"] == "swing" and d % 2:
                off += beat * feel["swing"]
            add(noise_hit(0.05, decay=0.012), tb + off, 0.05 if feel["hats"] != "soft" else 0.025,
                pan=0.25 if d % 2 else -0.15)
    # melodi (pentatonik arpej)
    penta = [0, 3, 5, 7, 10] if minor else [0, 2, 4, 7, 9]
    for k in range(int(total / (beat / 2))):
        if rng.random() < feel["arp"] and k * beat / 2 > beat:
            m = root + 12 + penta[int(rng.integers(5))] + 12 * int(rng.random() < 0.25)
            add(tone(hz(m), 0.5, harmonics=3, decay=0.16), k * beat / 2, 0.06,
                pan=float(rng.uniform(-0.5, 0.5)))
    # editoryal icin hafif plak cizirtisi
    if style == "editoryal":
        crackle = (rng.random(n) < 0.0008) * rng.standard_normal(n) * 0.08
        mix_l += crackle
        mix_r += crackle
    # kick'e gore hafif nefes alma (sidechain), giris/cikis
    fade = np.clip(t_all / 0.6, 0, 1) * np.clip((total + 0.3 - t_all) / 1.6, 0, 1)
    stereo = np.stack([mix_l, mix_r], axis=1) * fade[:, None]
    rms = float(np.sqrt(np.mean(stereo ** 2))) or 1e-6
    stereo = stereo * (10 ** (-17 / 20) / rms)                         # sabit ses seviyesi (~-17 dBFS)
    stereo = np.tanh(stereo * 1.1) * 0.9                               # yumusak sinirlayici
    pcm = (stereo * 32767).astype("<i2")
    path = tempfile.mktemp(suffix=".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    print(f"Muzik uretildi: {bpm} BPM, {'minor' if minor else 'major'}, ton {root}")
    return path


REELS_TITLES = ["YENİ FAVORİLERİN", "SEZONUN SEÇKİSİ", "RAHATLIK ZAMANI", "BU HAFTA NE GİYSEK?", "STİL NOTLARI"]
REELS_WORD_SETS = ["RAHAT.|ŞIK.|SENİN.", "KONFOR.|STİL.|SEN.", "YUMUŞAK.|ZAMANSIZ.|RAHAT.", "GÜNDÜZ.|GECE.|HER AN."]
REELS_STYLES = {
    "sinematik": "Sinematik: yavas kamera hareketleri, kolaj ve kelime vuruslari",
    "editoryal": "Editoryal: dergi sayfasi gibi cerceveli kareler, numarali urunler",
    "ritim": "Ritim: cok hizli kesmeler, flaslar ve marka renginde kelime patlamalari",
    "kolaj": "Kolaj: bolunmus ekranlar ve 2x2 izgarada bulusan urunler",
    "altyazi": "Hareketli altyazi: urun adi kelime kelime ekrana gelir",
    "yeni": "Yeni gelenler: acilis sorusu ve yumusak kayan urunler",
    "detay": "Bir takim, uc detay: ust, alt ve yakin bakis",
}


def pan_region(img, W, H, t, direction, zoom=1.08):
    """1080x1920 goruntuden W x H oraninda bir bolgeyi kaydirarak alir."""
    Image = pil()[0]
    s = min(RW / W, RH / H) / zoom
    rw, rh = int(W * s), int(H * s)
    mx, my = RW - rw, RH - rh
    e = ease(t)
    x, y = mx // 2, int(my * 0.42)
    if direction == "up":
        y = int(my * (1 - e))
    elif direction == "down":
        y = int(my * e)
    elif direction == "left":
        x = int(mx * (1 - e))
    elif direction == "right":
        x = int(mx * e)
    return img.crop((x, y, x + rw, y + rh)).resize((W, H), Image.BILINEAR)


def build_sinematik(c):
    Image, ImageOps, ImageEnhance, ImageFilter = c["Image"], c["ImageOps"], c["ImageEnhance"], c["ImageFilter"]
    shots, firsts, brand, vig = c["shots"], c["firsts"], c["brand"], c["vig"]
    segs = []
    base0 = ImageEnhance.Brightness(shots[-1][0]).enhance(0.55)

    def intro(t):
        fr = motion(base0, t, "zout", 0.14)
        return draw_text_layer(fr, [
            (c["title"], "bold", 92, (255, 255, 255), (RW // 2, RH // 2 - 30 + int(70 * (1 - ease(t / 0.45)))), "mm", t / 0.45, 0),
            (c["sub"], "medium", 40, (255, 255, 255), (RW // 2, RH // 2 + 70), "mm", (t - 0.35) / 0.4, 14)])
    segs.append((intro, 1.5, "zoom"))
    moves = ["zin", "left", "zout", "up", "right", "zin", "down", "zout"]
    trans = ["cut", "slide", "flash", "fade", "cut", "slide", "fade", "flash"]
    collage_at = min(4, len(shots)) if len(firsts) >= 3 else -1
    for i, (img, p) in enumerate(shots):
        mv = moves[i % len(moves)]
        segs.append((lambda t, img=img, mv=mv: c["vig_on"](motion(img, t, mv)), c["shot"], trans[i % len(trans)]))
        if i + 1 == collage_at:
            pw = (RW - 16) // 3
            panels = [ImageOps.fit(im_, (pw, RH), centering=(0.5, 0.4)) for im_, _ in firsts[:3]]

            def collage(t, panels=panels, pw=pw):
                fr = Image.new("RGB", (RW, RH), (255, 255, 255))
                for k, pn in enumerate(panels):
                    a = ease((t - k * 0.12) / 0.35)
                    y = int(RH * (1 - a)) if k % 2 == 0 else int(-RH * (1 - a))
                    fr.paste(pn.crop((0, int(40 * t), pw, RH)).resize((pw, RH)), (k * (pw + 8), y))
                return fr
            segs.append((collage, 1.8, "flash"))
    words = c["words"]
    blur_bg = ImageEnhance.Brightness(shots[-1][0].filter(ImageFilter.GaussianBlur(28))).enhance(0.6)
    per = 0.5

    def wordcard(t):
        T = t * per * len(words)
        k = min(int(T / per), len(words) - 1)
        lt = (T - k * per) / per
        return draw_text_layer(motion(blur_bg, t, "zin", 0.06), [
            (words[k], "bold", int(150 * (1.15 - 0.15 * ease(lt / 0.5))), (255, 255, 255), (RW // 2, RH // 2), "mm", lt / 0.25, 0)])
    if words:
        segs.append((wordcard, per * len(words), "slide"))
    segs.append((outro_card(brand, (255, 255, 255)), 2.2, None))
    return segs


def outro_card(bg, fg, sub_col=None):
    Image = pil()[0]
    sub_col = sub_col or tuple(min(255, int(v * 0.85 + 255 * 0.15)) for v in fg)

    def outro(t):
        fr = Image.new("RGB", (RW, RH), bg)
        return draw_text_layer(fr, [
            ("RELAX MODE", "bold", 112, fg, (RW // 2, RH // 2 - 40), "mm", t / 0.35, int(4 + 16 * ease(t / 0.8))),
            ("relaxmode.com.tr", "medium", 46, sub_col, (RW // 2, RH // 2 + 80), "mm", (t - 0.35) / 0.4, 0),
            ("Ürünler profildeki linkte", "medium", 38, sub_col, (RW // 2, RH // 2 + 150), "mm", (t - 0.55) / 0.4, 0)])
    return outro


def build_editoryal(c):
    Image, ImageDraw = c["Image"], c["ImageDraw"]
    shots, brand = c["shots"], c["brand"]
    paper, ink = (246, 241, 233), (30, 26, 24)
    FW, FH = 900, 1420
    fx, fy = (RW - FW) // 2, 250
    segs = []

    def intro(t):
        fr = Image.new("RGB", (RW, RH), paper)
        words = c["title"].split()
        items = []
        for k, w_ in enumerate(words[:3]):
            a = (t - k * 0.18) / 0.4
            items.append((w_, "bold", 120, ink, (110, 760 + k * 150 + int(40 * (1 - ease(a)))), "ls", a, 0))
        items.append((c["sub"], "medium", 36, brand, (114, 760 + min(len(words), 3) * 150 + 10), "ls", (t - 0.5) / 0.4, 12))
        d = ImageDraw.Draw(fr)
        d.line((110, 560, 110 + int(300 * ease(t / 0.6)), 560), fill=brand, width=8)
        return draw_text_layer(fr, items)
    segs.append((intro, 1.7, "slide"))
    n = len(shots)
    for i, (img, p) in enumerate(shots):
        mv = ["zin", "zout"][i % 2]

        def page(t, img=img, p=p, i=i, mv=mv):
            fr = Image.new("RGB", (RW, RH), paper)
            inner = c["ImageOps"].fit(motion(img, t, mv, 0.08), (FW, FH), Image.BILINEAR, centering=(0.5, 0.4))
            fr.paste(inner, (fx, fy))
            d = ImageDraw.Draw(fr)
            d.rectangle((fx - 2, fy - 2, fx + FW + 1, fy + FH + 1), outline=ink, width=2)
            return draw_text_layer(fr, [
                (f"{i + 1:02d} / {n:02d}", "medium", 34, ink, (fx, fy - 50), "ls", 1, 6),
                ("RELAX MODE", "medium", 30, brand, (fx + FW, fy - 50), "rs", 1, 8),
                (tr_upper(clean_title(p))[:34], "bold", 40, ink, (fx, fy + FH + 90), "ls", t / 0.25, 3)])
        segs.append((page, c["shot"] + 0.3, "slide" if i % 2 == 0 else "fade"))
    if c["words"]:
        words, per = c["words"], 0.55

        def wordcard(t):
            T = t * per * len(words)
            k = min(int(T / per), len(words) - 1)
            lt = (T - k * per) / per
            fr = Image.new("RGB", (RW, RH), paper)
            return draw_text_layer(fr, [(words[k], "bold", 150, ink, (RW // 2, RH // 2), "mm", lt / 0.2, int(10 * ease(lt)))])
        segs.append((wordcard, per * len(words), "fade"))
    segs.append((outro_card(brand, (255, 255, 255)), 2.2, None))
    return segs


def build_ritim(c):
    Image, ImageEnhance = c["Image"], c["ImageEnhance"]
    shots, brand, words = c["shots"], c["brand"], c["words"] or ["RAHAT."]
    segs = []

    def intro(t):
        fr = Image.new("RGB", (RW, RH), brand)
        sc = 1.6 - 0.6 * ease(t / 0.3)
        return draw_text_layer(fr, [
            (c["title"], "bold", int(88 * sc), (255, 255, 255), (RW // 2, RH // 2), "mm", t / 0.15, 0),
            (c["sub"], "medium", 38, (255, 230, 230), (RW // 2, RH // 2 + 110), "mm", (t - 0.4) / 0.2, 14)])
    segs.append((intro, 1.0, "flash"))
    dur = max(1.2, c["shot"] * 0.6)
    wi = 0
    for i, (img, p) in enumerate(shots):
        mv = ["zin", "zout"][i % 2]
        segs.append((lambda t, img=img, mv=mv: c["vig_on"](motion(img, t, mv, 0.18)), dur, ["cut", "flash"][i % 2]))
        if i % 3 == 2 and wi < len(words):
            w_ = words[wi]
            wi += 1
            dark = ImageEnhance.Brightness(img).enhance(0.35)

            def burst(t, w_=w_, dark=dark):
                fr = Image.blend(dark, Image.new("RGB", (RW, RH), brand), 0.55)
                return draw_text_layer(fr, [(w_, "bold", int(170 * (1.25 - 0.25 * ease(t / 0.4))), (255, 255, 255),
                                             (RW // 2, RH // 2), "mm", 1, 0)])
            segs.append((burst, 0.45, "cut"))
    # son: tum urunlerin hizli tekrar kesmesi
    for k, (img, p) in enumerate(c["firsts"][:4]):
        segs.append((lambda t, img=img: motion(img, t, "zin", 0.25), 0.28, "cut"))
    segs.append((outro_card(brand, (255, 255, 255)), 2.0, None))
    return segs


def build_kolaj(c):
    Image, ImageOps = c["Image"], c["ImageOps"]
    shots, firsts, brand = c["shots"], c["firsts"], c["brand"]
    segs = []
    HH = (RH - 10) // 2
    base0 = shots[-1][0]

    def intro(t):
        fr = Image.new("RGB", (RW, RH), (255, 255, 255))
        top = pan_region(base0, RW, HH, t, "left")
        fr.paste(top, (0, int(-HH * (1 - ease(t / 0.4)))))
        d_bg = Image.new("RGB", (RW, HH), brand)
        fr.paste(d_bg, (0, HH + 10 + int(HH * (1 - ease((t - 0.15) / 0.4)))))
        return draw_text_layer(fr, [
            (c["title"], "bold", 78, (255, 255, 255), (RW // 2, HH + 10 + HH // 2 - 20), "mm", (t - 0.45) / 0.3, 0),
            (c["sub"], "medium", 36, (255, 235, 235), (RW // 2, HH + 10 + HH // 2 + 70), "mm", (t - 0.6) / 0.3, 12)])
    segs.append((intro, 1.6, "slide"))
    pairs = [shots[i:i + 2] for i in range(0, len(shots), 2)]
    for j, pr in enumerate(pairs):
        if len(pr) == 1:
            pr = pr + [next((x for x in firsts if x[0] is not pr[0][0]), pr[0])]
        (a_img, _), (b_img, _) = pr[0], pr[1]

        def split(t, a_img=a_img, b_img=b_img, j=j):
            fr = Image.new("RGB", (RW, RH), (255, 255, 255))
            d1, d2 = (("left", "right") if j % 2 == 0 else ("up", "down"))
            fr.paste(pan_region(a_img, RW, HH, t, d1), (0, 0))
            fr.paste(pan_region(b_img, RW, HH, t, d2), (0, HH + 10))
            return fr
        segs.append((split, c["shot"] + 0.5, ["slide", "flash", "fade"][j % 3]))
    grid = [im_ for im_, _ in (firsts * 4)[:4]]
    GW, GH = (RW - 10) // 2, (RH - 10) // 2

    def grid4(t):
        fr = Image.new("RGB", (RW, RH), (255, 255, 255))
        for k, im_ in enumerate(grid):
            a = ease((t - k * 0.1) / 0.35)
            x, y = (k % 2) * (GW + 10), (k // 2) * (GH + 10)
            tile = ImageOps.fit(im_, (GW, GH), centering=(0.5, 0.4))
            ox = int((-GW if k % 2 == 0 else GW) * (1 - a))
            fr.paste(tile, (x + ox, y))
        if c["words"]:
            fr = draw_text_layer(fr, [(" ".join(w_.rstrip(".") for w_ in c["words"]), "bold", 64, (255, 255, 255),
                                       (RW // 2, RH // 2), "mm", (t - 0.6) / 0.3, 4)])
        return fr
    segs.append((grid4, 2.0, "zoom"))
    segs.append((outro_card(brand, (255, 255, 255)), 2.2, None))
    return segs


# ------------------------------------------------- yeni kurgular (yalnizca secilirse calisir)
def on_color(bg):
    """Zemin rengine gore okunur yazi rengi."""
    def ch(v):
        v /= 255
        return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return (28, 31, 59) if .2126 * ch(bg[0]) + .7152 * ch(bg[1]) + .0722 * ch(bg[2]) > .3 else (255, 255, 255)


def pill(frame, text, y, size, bg, fg, a=1.0, left=None):
    """Ortalanmis yuvarlak kutu icinde yazi. a: belirme orani 0-1."""
    Image, ImageDraw, _, _ = pil()
    a = ease(a)
    if a <= 0:
        return frame
    f = font("bold", size)
    d0 = ImageDraw.Draw(frame)
    while size > 30 and d0.textlength(text, font=f) > RW - 160:
        size = int(size * .92)
        f = font("bold", size)
    w, h = int(d0.textlength(text, font=f) + size * .9), int(size * 1.55)
    layer = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y += int(40 * (1 - a))
    x0 = (RW - w) // 2 if left is None else left      # left verilirse sola yaslanir
    d.rounded_rectangle((x0, y - h // 2, x0 + w, y + h // 2), 28, fill=tuple(bg) + (int(255 * a),))
    d.text((x0 + w // 2, y), text, font=f, fill=tuple(fg) + (int(255 * a),), anchor="mm")
    return Image.alpha_composite(frame.convert("RGBA"), layer).convert("RGB")


def price_text(p):
    """Panelde 'Reels'te fiyat' acikse (REELS_PRICE=1) guncel fiyat, degilse bos."""
    if env("REELS_PRICE", "0") != "1":
        return ""
    _, now, cart, _ = price_info(p)
    if cart:
        return f"Sepette {tl(cart)} TL"
    return f"{tl(now)} TL" if now else ""


def build_altyazi(c):
    """Hareketli altyazi: urun adi kelime kelime ekrana gelir."""
    brand, fg, navy, white = c["brand"], on_color(c["brand"]), (28, 31, 59), (255, 255, 255)
    segs = []
    for i, (img, p) in enumerate(c["shots"][:5]):
        words = clean_title(p).split(" · ")[0].split()[:6]
        lines = [" ".join(words[k:k + 2]) for k in range(0, len(words), 2)]
        price = price_text(p)
        if price:
            lines.append(price)

        def shot(t, img=img, lines=lines, i=i):
            fr = motion(img, t, ["zin", "zout"][i % 2], 0.10)
            now = min(len(lines) - 1, int(t * 1.5 * len(lines)))
            for k, line in enumerate(lines):
                on = k == now
                fr = pill(fr, line, 1180 + k * 150, 82, brand if on else white, fg if on else navy,
                          (t - k / (1.5 * len(lines))) * 7)
            return fr
        segs.append((shot, max(3.0, c["shot"] + .8), ["whip", "wipe", "strips", "circle"][i % 4]))
    segs.append((outro_card(brand, fg), 2.8, None))
    return segs


def build_yeni(c):
    """Yeni gelenler: acilis sorusu, urunler yumusak kayarak gecer."""
    brand, fg, navy = c["brand"], on_color(c["brand"]), (28, 31, 59)
    Image = c["Image"]

    def intro(t):
        return draw_text_layer(Image.new("RGB", (RW, RH), brand), [
            (s, "bold", sz, fg, (RW // 2, y + int(60 * (1 - ease((t - k * .15) / .3)))), "mm", (t - k * .15) / .3, 0)
            for k, (s, sz, y) in enumerate((("BU HAFTA", 150, 700), ("NE", 190, 920), ("GELDİ?", 190, 1150)))])
    segs = [(intro, 2.4, "circle")]
    for i, (img, p) in enumerate(c["firsts"][:5]):
        name, price = clean_title(p).split(" · ")[0][:34], price_text(p)

        def shot(t, img=img, name=name, price=price):
            fr = pill(motion(img, t, "zin", 0.08), "YENİ", 190, 70, brand, fg, t * 5, left=50)
            fr = pill(fr, name, 1500, 48, (255, 255, 255), navy, (t - .1) * 5)
            return pill(fr, price, 1630, 84, brand, fg, (t - .25) * 5) if price else fr
        segs.append((shot, max(3.0, c["shot"] + .8), ["strips", "whip", "wipe", "circle"][i % 4]))
    segs.append((outro_card(brand, fg), 2.8, None))
    return segs


def build_detay(c):
    """Bir takim, uc detay: ayni fotografta ust, alt ve yakin bakis."""
    Image = c["Image"]
    brand, fg, navy, white = c["brand"], on_color(c["brand"]), (28, 31, 59), (255, 255, 255)
    sets = [x for x in c["shots"] if "TAKIM" in tr_upper(x[1].get("title", ""))]
    if not sets:                 # ust/alt parca anlatimi yalnizca takimlarda anlamli
        return build_yeni(c)
    img, p = sets[0]
    price = price_text(p)

    ImageDraw = c["ImageDraw"]

    def area(fx, fy, z):
        w, h = int(RW / z), int(RH / z)
        x = max(0, min(RW - w, int(RW * fx - w / 2)))
        y = max(0, min(RH - h, int(RH * fy - h / 2)))
        return img.crop((x, y, x + w, y + h)).resize((RW, RH), Image.LANCZOS)

    parts = ((.34, 1.8, "Üst parça"), (.69, 1.8, "Alt parça"), (.40, 2.5, "Yakından bak"))
    bases = [area(.5, fy, z) for fy, z, _ in parts]
    dim = c["ImageEnhance"].Brightness(img).enhance(.45)

    def lens(t):
        """Buyutec: karartilmis fotografta dolasan daire, sirayla uc bolgeyi buyutur."""
        stops = [(RW * .5, RH * fy) for fy, _, _ in parts]
        pos = min(2.999, t * 3)
        k, u = int(pos), pos - int(pos)
        a, b = stops[k], stops[min(k + 1, 2)]
        m = ease((u - .6) / .4)
        cx, cy = a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m
        r = int(330 * ease(t / .12))
        fr = dim.copy()
        if r > 10:
            src = img.crop((int(cx - r / 1.8), int(cy - r / 1.8), int(cx + r / 1.8), int(cy + r / 1.8))).resize((2 * r, 2 * r), Image.LANCZOS)
            mask = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            fr.paste(src, (int(cx) - r, int(cy) - r), mask)
            ImageDraw.Draw(fr).ellipse((cx - r, cy - r, cx + r, cy + r), outline=white, width=14)
        return pill(fr, "Yakından bakalım", 1720, 70, brand, fg, t * 6)

    def intro(t):
        fr = pill(motion(img, t, "zin", 0.08), "Bir takım,", 1330, 110, white, navy, t * 4)
        return pill(fr, "üç detay", 1510, 110, brand, fg, (t - .2) * 4)
    segs = [(intro, 2.4, "strips"), (lens, 3.6, "circle")]
    for base, (_, _, label), tr in zip(bases, parts, ("wipe", "whip", "strips")):
        def shot(t, base=base, label=label):
            return pill(motion(base, t, "zin", 0.12), label, 1640, 90, white, navy, (t - .15) * 5)
        segs.append((shot, 2.4, tr))

    def trio(t):
        """Uc detay yan yana bantlar halinde sagdan/soldan kayarak birlesir."""
        fr = Image.new("RGB", (RW, RH), brand)
        h = (RH - 24) // 3
        for k, base in enumerate(bases):
            q = ease((t - k * .12) / .4)
            band = c["ImageOps"].fit(motion(base, t, "zin", 0.08), (RW, h), Image.BILINEAR, centering=(.5, .42))
            fr.paste(band, (int((1 - q) * RW) * (1 if k % 2 == 0 else -1), k * (h + 12)))
        return pill(fr, price, 1780, 90, brand, fg, (t - .55) * 4) if price else fr
    segs.append((trio, 3.0, "circle"))
    segs.append((outro_card(brand, fg), 2.8, None))
    return segs


STYLE_BUILDERS = {"sinematik": build_sinematik, "editoryal": build_editoryal, "ritim": build_ritim, "kolaj": build_kolaj,
                  "altyazi": build_altyazi, "yeni": build_yeni, "detay": build_detay}
CLASSIC_STYLES = ["sinematik", "editoryal", "ritim", "kolaj"]   # secim yoksa otomatik donen kurgular

def tr_upper(s):
    return (s or "").replace("i", "İ").replace("ı", "I").upper()


def pick_style(state):
    allowed = [x.strip() for x in env("REELS_STYLE_LIST", "").split(",") if x.strip() in STYLE_BUILDERS] or CLASSIC_STYLES
    if env("REELS_STYLE", "") in STYLE_BUILDERS:    # tek kurgu elle secildiyse
        allowed = [env("REELS_STYLE", "")]
    last = (state or {}).get("last_reels_style")
    choice = random.choice([s_ for s_ in allowed if s_ != last] or allowed)
    if state is not None:
        state["last_reels_style"] = choice
    return choice


def render_reels(products, style=None):
    """Yaratici Reels: fiyatsiz. Her seferinde farkli kurgu stili, baslik ve kelimeler.
    products: [(urun, [kaynak gorseller])]. MP4 bytes, kapak JPEG bytes ve sure dondurur."""
    import io
    import subprocess
    import tempfile
    Image, ImageDraw, _, ImageOps = pil()          # once Pillow'u yukle/kur
    from PIL import ImageEnhance, ImageFilter
    state = STATE_REF.get("state")
    style = style or pick_style(state)

    shots = []
    for p, srcs in products:
        for src in srcs:
            img = load_frame_image(src)
            if img is not None:
                shots.append((img, p))
    if not shots:
        raise RuntimeError("Reels icin kullanilabilir gorsel yok")
    firsts = []
    for img, p in shots:
        if all(p is not q for _, q in firsts):
            firsts.append((img, p))
    vig = vignette_layer()

    def pick(var, pool, key):
        own = env(var, "")
        if own:
            return own
        last = (state or {}).get(key)
        ch = random.choice([x for x in pool if x != last] or pool)
        if state is not None:
            state[key] = ch
        return ch
    title = pick("REELS_TITLE", REELS_TITLES, "last_reels_title")
    # muzik temposu ile cekim suresi eslesir: her cekim 2 vurus
    # her cekim 4 vurus (uzun cekimlerde) ya da 2 vurus surer; kesmeler vurusa denk gelir
    try:
        want = max(0.8, min(5.0, float(env("REELS_SHOT", "2.5") or 2.5)))
    except ValueError:
        want = 2.5
    beats = 4 if want >= 1.8 else 2
    bpm = int(max(84, min(128, round(60 * beats / want))))
    shot = 60.0 * beats / bpm
    words_raw = pick("REELS_WORDS", REELS_WORD_SETS, "last_reels_words")
    ctx = {
        "Image": Image, "ImageDraw": ImageDraw, "ImageOps": ImageOps, "ImageEnhance": ImageEnhance,
        "ImageFilter": ImageFilter, "shots": shots, "firsts": firsts, "vig": vig,
        "vig_on": lambda fr: Image.alpha_composite(fr.convert("RGBA"), vig).convert("RGB"),
        "brand": hex_rgb(env("BRAND_COLOR", "#99061E")), "shot": shot,
        "title": title, "sub": env("REELS_SUBTITLE", "") or "RELAX MODE",
        "words": [w.strip() for w in words_raw.split("|") if w.strip()][:4],
    }
    segs = STYLE_BUILDERS[style](ctx)
    print(f"Reels kurgu stili: {style} · baslik: {title}")

    xf = 0.28
    total = sum(dur for _, dur, _ in segs)
    nframes = int(total * FPS)
    starts, acc = [], 0.0
    for _, dur, _ in segs:
        starts.append(acc)
        acc += dur

    music, generated = None, None
    mdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
    if os.path.isdir(mdir):
        tracks = [os.path.join(mdir, f) for f in os.listdir(mdir) if f.lower().endswith((".mp3", ".m4a", ".wav"))]
        music = random.choice(tracks) if tracks else None
    if not music and env("REELS_MUSIC", "auto") != "off":
        try:
            music = generated = generate_music(total, style, bpm)
        except Exception as e:
            print(f"UYARI: muzik uretilemedi ({e}); video sessiz olacak.")

    out_path = tempfile.mktemp(suffix=".mp4")
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}", "-r", str(FPS), "-i", "-"]
    if music:
        print(f"Muzik: {'programin besteledigi orijinal muzik' if generated else os.path.basename(music)}")
        cmd += ["-i", music]
        afilter = f"afade=t=in:st=0:d=0.4,afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5"
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
        afilter = "anull"
    cmd += ["-filter:a", afilter, "-map", "0:v", "-map", "1:a", "-t", f"{total:.2f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
            "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cover = None
    try:
        for i in range(nframes):
            t = i / FPS
            k = max(j for j, st in enumerate(starts) if st <= t)
            gen, dur, tr = segs[k]
            local = min((t - starts[k]) / dur, 1.0)
            fr = gen(local)
            xl = .65 if tr in FANCY else xf
            if tr and tr != "cut" and k + 1 < len(segs) and t > starts[k] + dur - min(xl, dur / 2):
                x_ = min(xl, dur / 2)
                fr = transition(tr, (t - (starts[k] + dur - x_)) / x_, fr, segs[k + 1][0](0.0), ctx["brand"])
            if cover is None and k == 1 and local > 0.4:
                cover = fr.copy()
            proc.stdin.write(fr.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg video olusturamadi")
    except BrokenPipeError:
        proc.wait()
        raise RuntimeError("ffmpeg beklenmedik sekilde kapandi")
    with open(out_path, "rb") as f:
        video = f.read()
    os.remove(out_path)
    if generated and os.path.exists(generated):
        os.remove(generated)
    buf = io.BytesIO()
    (cover or shots[0][0]).save(buf, "JPEG", quality=90)
    print(f"Reels videosu hazir: {total:.1f} sn, {len(video) / 1e6:.1f} MB, {len(shots)} cekim")
    return video, buf.getvalue(), total


REELS_OPENERS = [
    "Günün favorileri sizlerle ✨",
    "Bu haftanın en sevilenleri 🤍",
    "Kaçırmamanız gereken parçalar 🔥",
    "Yeni favorinizi seçin 💫",
    "Rahatlık ve şıklık bir arada 🌿",
]


REELS_QUESTIONS = [
    "Hangisi favoriniz? Numarasını yorumlara yazın 👇",
    "Sizce en şık hangisi? Yorumlarda buluşalım 💬",
    "Favorinizin numarasını yorumlara bırakın 👇",
    "Hangisini dolabınıza eklerdiniz? Yorumlara yazın 💬",
]


def reels_caption(items):
    custom = split_lines(env("REELS_OPENERS", ""))
    if env("OPENERS", "").strip() == "-":
        opener = ""
    else:
        opts = custom or REELS_OPENERS
        last = (STATE_REF.get("state") or {}).get("last_reels_opener")
        opener = random.choice([o for o in opts if o != last] or opts)
        if STATE_REF.get("state") is not None:
            STATE_REF["state"]["last_reels_opener"] = opener
    nums = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]
    lines = ([opener, ""] if opener else [])
    for i, p in enumerate(items):
        price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
        discounted = bool(price and sale and sale < price)
        code = product_code(p) if env("SHOW_POST_CODE", "1") == "1" else ""
        txt = f"{nums[i] if i < len(nums) else '•'} {clean_title(p)}"
        _, now, cart, cpct = price_info(p)
        if cart:
            txt += f" – {tl(price if discounted else now)} TL yerine sepette {tl(cart)} TL"
        elif discounted and env("SHOW_DISCOUNT", "1") == "1":
            txt += f" – {tl(price)} TL yerine {tl(sale)} TL"
        elif discounted:
            txt += f" – {tl(sale)} TL"
        elif price:
            txt += f" – {tl(price)} TL"
        if code:
            txt += f" (Kod: {code})"
        lines.append(txt)
    cta = env("CTA_TEXT", "Satın almak için profildeki linke tıklayın 👆")
    lines += ["", f"🛍️ {cta}"]
    if env("REELS_QUESTION", "1") == "1":
        qs = split_lines(env("REELS_QUESTIONS", "")) or REELS_QUESTIONS
        st = STATE_REF.get("state")
        last = (st or {}).get("last_reels_question")
        q = random.choice([x for x in qs if x != last] or qs)
        if st is not None:
            st["last_reels_question"] = q
        lines.append(q)
    seen, tags = set(), []
    pool = env("HASHTAGS", "#relaxmode").split() + ["#reels"]
    for p in items:
        pool += category_tags(p)
    for t in pool:
        t = t if t.startswith("#") else "#" + t
        if tr_lower(t) not in seen and len(tags) < 30:
            seen.add(tr_lower(t))
            tags.append(t)
    lines += ["", " ".join(tags)]
    return "\n".join(lines)[:2200]


def publish_reels(ig_user, token, video, caption, thumb_ms=2500):
    c = graph("POST", f"{ig_user}/media", {
        "media_type": "REELS", "upload_type": "resumable", "caption": caption,
        "share_to_feed": "true", "thumb_offset": str(thumb_ms), "access_token": token})
    uri = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{GRAPH_VERSION}/{c['id']}"
    req = urllib.request.Request(uri, data=video, method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(video)),
        "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Video yuklenemedi ({e.code}): {e.read().decode(errors='replace')[:300]}") from None
    for _ in range(60):                       # video isleme birkac dakika surebilir
        st = graph("GET", c["id"], {"fields": "status_code,status", "access_token": token})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram videoyu isleyemedi: {st.get('status', code)}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram videoyu zamaninda isleyemedi")
    return graph("POST", f"{ig_user}/media_publish", {"creation_id": c["id"], "access_token": token})["id"]


def run_reels(products, state, dry, ig_user, token):
    pil()                                            # gorsel isleme kutuphanesini en basta hazirla
    ffmpeg_exe()                                     # video kodlayiciyi en basta hazirla
    k = KEYS["reels"]
    want = max(2, min(6, int(env("REELS_COUNT", "4") or 4)))
    chosen = []
    for attempt in range(2):
        for p in pick_candidates(products, state, "reels", refill=True):
            if len(chosen) >= want:
                break
            srcs = sharp_sources(p, 2)
            if not srcs:
                mark_skipped(state, k["skipped"], p, "net gorsel yok")
                continue
            chosen.append((p, srcs))
        if chosen or not state.get(k["posted"]):
            break
        state[k["posted"]] = []
    if not chosen:
        return 0
    print("Reels urunleri: " + ", ".join(clean_title(p) for p, _ in chosen))
    video, cover, total = render_reels(chosen)
    caption = reels_caption([p for p, _ in chosen])
    print("\n================ REELS ACIKLAMASI ================")
    print(caption)
    print("==================================================\n")
    stamp = int(time.time())
    hosted = host_files({f"reels-{stamp}.jpg": cover, f"reels-{stamp}.mp4": video})
    info = {
        "type": "reels", "id": ",".join(str(p["id"]) for p, _ in chosen),
        "title": " · ".join(clean_title(p) for p, _ in chosen), "caption": caption,
        "image": hosted.get(f"reels-{stamp}.jpg", ""), "video": hosted.get(f"reels-{stamp}.mp4", ""),
        "category": " > ".join(cat_parts(chosen[0][0])), "link": chosen[0][0].get("link", ""),
        "links": [p.get("link", "") for p, _ in chosen],
        "style": state.get("last_reels_style", ""),
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if dry:
        print("DRY_RUN acik: Reels paylasilmadi.")
        state.setdefault("preview", []).append(info)
        return len(chosen)
    info["media_id"] = publish_reels(ig_user, token, video, caption)
    print(f"Reels paylasildi. Medya kimligi: {info['media_id']}")
    for p, _ in chosen:
        state.setdefault(k["posted"], []).append(group_key(p))
    state.setdefault("history", []).append(info)
    return len(chosen)


# ---------------------------------------------------------------- urun secimi
# Post ve story'ler urunleri birbirinden bagimsiz sirayla dolasir.
KEYS = {
    "post":  {"posted": "posted",       "skipped": "skipped"},
    "story": {"posted": "story_posted", "skipped": "story_skipped"},
    "reels": {"posted": "reels_posted", "skipped": "reels_skipped"},
}


def group_key(p):
    g = p.get("item_group_id") or p["id"]
    if p.get("color_label"):                       # cok renkli urunde her renk ayri
        return f"{g}|{p['color_label']}"
    return g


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
    prefix = {"story": "STORY", "reels": "REELS"}.get(mode, "POST")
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


def selected_codes(mode):
    """Panelden urun koduyla secim: STORY_CODES / POST_CODES / REELS_CODES
    {"codes": ["R1019R", ...], "date": "YYYY-AA-GG" (sadece o gun) ya da ""}."""
    prefix = {"story": "STORY", "reels": "REELS"}.get(mode, "POST")
    v = _json_var(f"{prefix}_CODES")
    if not v:
        return []
    d = (v.get("date") or "").strip()
    if d and d != story_day().date().isoformat():
        return []
    return [norm_code(c) for c in v.get("codes", []) if norm_code(c)]


def norm_code(c):
    return re.sub(r"\s+", "", str(c or "")).upper()


def product_codes(p):
    """Bir urunun eslesebilecegi kodlar: basliktaki kod, urun id'si, mpn."""
    return {norm_code(x) for x in (product_code(p), p.get("id"), p.get("mpn")) if norm_code(x)}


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


SKIP_DAYS = 3


def mark_skipped(state, key, p, reason):
    state.setdefault(key, {})[group_key(p)] = {
        "reason": reason, "title": clean_title(p),
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def active_skips(state, key):
    """Gorseli yetersiz diye atlanan urunler 3 gun sonra yeniden denenir
    (bu surede sitedeki fotograf degismis olabilir). Eski bicimdeki kayitlar hemen yeniden denenir."""
    out, now, keep = {}, datetime.now(timezone.utc), {}
    for g, v in (state.get(key) or {}).items():
        if isinstance(v, dict) and v.get("reason") == "manuel":
            out[g] = keep[g] = v
            continue
        if isinstance(v, str) and v == "manuel":
            out[g] = keep[g] = v
            continue
        try:
            fresh = isinstance(v, dict) and (now - datetime.fromisoformat(v["at"])) < timedelta(days=SKIP_DAYS)
        except (KeyError, ValueError):
            fresh = False
        if fresh:
            out[g] = keep[g] = v
    state[key] = keep
    return out


SUMMER_WORDS = ("şort", "askılı", "kapri", "bermuda", "kısa kol", "sıfır kol", "kolsuz", "atlet", "mayo", "bikini", "plaj")
WINTER_WORDS = ("termal", "polar", "peluş", "welsoft", "kadife", "mont", "kaban", "kazak", "3 iplik", "içi tüylü")


def off_season(p, month=None):
    """Ekim-Mart arasi yazlik, Mayis-Eylul arasi kislik urun. Panelden SEASON_FILTER=0 ile kapatilir."""
    if env("SEASON_FILTER", "1") == "0":
        return False
    month = month or now_tr().month
    words = SUMMER_WORDS if month >= 10 or month <= 3 else WINTER_WORDS if 5 <= month <= 9 else ()
    text = " " + tr_lower(p.get("title", "") + " " + " ".join(cat_parts(p)))
    return any(" " + w in text for w in words)


def pick_candidates(products, state, mode, refill=False):
    """Her urun grubundan (bedenler/renkler) tek temsilci; stokta; paylasilmamis;
    secili kategorilerde. Once indirimdekiler, sonra digerleri; rastgele sira."""
    k = KEYS[mode]
    groups = {}
    for p in products:
        if in_stock(p) and (selected_codes(mode) or not off_season(p)):
            groups.setdefault(group_key(p), p)
    codes = selected_codes(mode)
    if codes:
        wanted = set(codes)
        filtered = {g: p for g, p in groups.items() if product_codes(p) & wanted}
        found = set().union(*(product_codes(p) for p in filtered.values())) & wanted if filtered else set()
        missing = [c for c in codes if c not in found]
        if missing:
            print("UYARI: su urun kodlari stokta/XML'de bulunamadi: " + ", ".join(missing))
        if filtered:
            print(f"Urun kodu secimi: {', '.join(codes)} -> {len(filtered)} urun (kategori secimi bu tur icin kullanilmadi)")
            groups = filtered
            cats = None
        else:
            print("UYARI: Girilen urun kodlarinin hicbiri stokta degil; kategori secimine donuluyor.")
            cats = selected_categories(mode)
    else:
        cats = selected_categories(mode)
    if cats:
        filtered = {g: p for g, p in groups.items() if in_categories(p, cats)}
        if filtered:
            print(f"Kategori filtresi: {', '.join(cats)} -> {len(filtered)} urun")
            groups = filtered
        else:
            print(f"UYARI: Secili kategorilerde ({', '.join(cats)}) stokta urun yok; tum urunlerden seciliyor.")
    posted = set(state.get(k["posted"], []))
    skipped = active_skips(state, k["skipped"])
    pool = [p for g, p in groups.items() if g not in posted and g not in skipped]
    if not pool and groups:
        print("Bu urunlerin hepsi paylasildi; bu urunler icin liste sifirlaniyor ve basa donuluyor.")
        state[k["posted"]] = [g for g in state.get(k["posted"], []) if g not in groups]
        pool = [p for g, p in groups.items() if g not in skipped]
    on_sale = [p for p in pool if is_on_sale(p)]
    regular = [p for p in pool if not is_on_sale(p)]
    random.shuffle(on_sale)
    random.shuffle(regular)
    out = on_sale + regular
    if refill:
        # Reels icin: paylasilmamis urun az kaldiysa, secili kategorilerden daha once
        # paylasilmis urunleri de sona ekle (en eski paylasilan once) ki video tek urune dusmesin.
        order = {g: i for i, g in enumerate(state.get(k["posted"], []))}
        seen = {group_key(p) for p in out}
        again = [p for g, p in groups.items() if g not in seen and g not in skipped]
        again.sort(key=lambda p: order.get(group_key(p), -1))
        out += again
    return out


def code_list(products):
    """Panel icin: stoktaki urunlerin kodlari ve adlari [[kod, ad], ...]."""
    seen = {}
    for p in products:
        if not in_stock(p):
            continue
        c = product_code(p)
        if c and norm_code(c) not in seen:
            t = clean_text(p.get("title", ""), 120)
            t = re.sub(r"\s*-+\s*[A-Za-z]*\d[\w-]*\s*$", "", re.sub(r"^Erkak\b", "Erkek", t))
            seen[norm_code(c)] = [c, t]
    return sorted(seen.values(), key=lambda x: x[1])


def is_on_sale(p):
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    return bool(price and sale and sale < price)


def clean_title(p):
    title = clean_text(p.get("title", ""), 120)
    title = re.sub(r"^Erkak\b", "Erkek", title)                  # sitedeki yazim hatasi
    title = re.sub(r"\s*-+\s*[A-Za-z]*\d[\w-]*\s*$", "", title)   # "... - 45367" kodunu at
    if p.get("color_label"):
        title += " · " + p["color_label"]
    return title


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


# Urun turune gore hazir acilis cumleleri (kategori adinda gecen kelimeye gore)
OPENER_GROUPS = [
    (("pijama", "gecelik", "sabahlık", "sabahlik", "ev giyim", "lounge"), [
        "Evde rahatlığın keyfini çıkarın 🌙",
        "Tatlı rüyalar burada başlar 💤",
        "Evde de şık olmak mümkün 🏡",
        "Günün yorgunluğunu atmanın en rahat yolu 🤍",
    ]),
    (("eşofman", "esofman", "tayt", "spor", "sweat", "jogger"), [
        "Spordan sokağa, gün boyu konfor 👟",
        "Hareket özgürlüğü sizde 💪",
        "Rahatlıktan ödün vermeyenlere 🌿",
        "Gün boyu yanınızda olacak bir parça ✨",
    ]),
    (("elbise", "etek", "tunik"), [
        "Bu sezonun favorisi geldi ✨",
        "Şıklığın en rahat hali 💫",
        "Her ortama yakışan bir parça 🤍",
        "Gardırobunuza yakışacak yeni parça 💫",
    ]),
    (("atlet", "fanila", "külot", "kulot", "boxer", "slip", "iç giyim", "ic giyim", "sütyen", "body", "çorap"), [
        "Gün boyu nefes alan konfor 🌿",
        "Temel parçaların en rahatı 🤍",
        "Konforu sevenler için 🌿",
        "Her gün giyeceğiniz o parça ✨",
    ]),
    (("bikini", "mayo", "plaj"), [
        "Yaz geldi, hazır mısınız? ☀️",
        "Tatil valizinin yıldızı 🌊",
    ]),
]
GENERIC_OPENERS = [
    "Rahatlığın yeni adı 🤍",
    "Yeni favoriniz olabilir ✨",
    "Konforu sevenler için 🌿",
    "Gardırobunuza yakışacak yeni parça 💫",
]
DISCOUNT_OPENERS = [
    "Kaçırılmayacak fiyat, vazgeçilmeyecek rahatlık 🔥",
    "Bu fiyata kaçmaz 🔥",
    "İndirim fırsatını kaçırmayın 🛍️",
]
DEFAULT_OPENERS = GENERIC_OPENERS          # geriye donuk uyumluluk
STATE_REF = {}   # build_caption'in son kullanilan cumleyi hatirlamasi icin


def split_lines(text):
    return [x.strip() for x in re.split(r"\n|\|", text or "") if x.strip()]


def opener_options(p):
    """Oncelik: panelde kategoriye yazilan cumleler > paneldeki genel cumleler >
    urun turune gore hazir cumleler. Hazir cumlelerde yuksek indirimde fiyat vurgusu da eklenir."""
    parts = cat_parts(p)
    try:
        custom = json.loads(env("CATEGORY_OPENERS", "") or "{}")
        custom = {norm(k): v for k, v in custom.items()} if isinstance(custom, dict) else {}
    except json.JSONDecodeError:
        custom = {}
    for i in range(len(parts), 0, -1):
        opts = split_lines(custom.get(norm(" > ".join(parts[:i])), ""))
        if opts:
            return opts
    general = split_lines(env("OPENERS", ""))
    if general:
        return general
    text = norm(" ".join(parts) + " " + p.get("title", ""))
    opts = []
    for keys, lines in OPENER_GROUPS:
        if any(k in text for k in keys):
            opts = list(lines)
            break
    opts = opts or list(GENERIC_OPENERS)
    price, sale = parse_price(p.get("price")), parse_price(p.get("sale_price"))
    if price and sale and sale < price and (price - sale) / price >= 0.3:
        opts += DISCOUNT_OPENERS[:2]
    return opts


def pick_opener(p=None):
    if env("OPENERS", "").strip() == "-":
        return ""
    options = opener_options(p or {})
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
    opener = pick_opener(p)
    lines = ([opener, ""] if opener else []) + [f"✨ {title}"]
    if price and sale and sale < price and env("SHOW_DISCOUNT", "1") == "0":
        lines.append(f"💰 {tl(sale)} TL")
    elif price and sale and sale < price:
        pct = round((price - sale) / price * 100)
        lines.append(f"🔥 %{pct} indirim: {tl(price)} TL yerine {tl(sale)} TL")
    elif price:
        lines.append(f"💰 {tl(price)} TL")
    _, now, cart, cpct = price_info(p)
    if cart:
        lines.append(f"🛒 Sepette ek %{cpct} indirimle {tl(cart)} TL")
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
    dakikasi 1 olan zamanlama story, 2 olan reels, 0 olan post.
    Diger dakikalar (yedek tetikleyici) 'auto': o an yapilmasi gereken ne varsa onu yapar."""
    mode = env("MODE", "").lower()
    if mode in ("post", "story", "reels", "auto"):
        return mode
    sched = env("SCHEDULE", "")
    minute = sched.split()[0] if sched else ""
    if minute == "1":
        return "story"
    if minute == "2":
        return "reels"
    if minute == "0" or not sched:
        return "post"
    return "auto"


def schedule_hours():
    """Workflow dosyasindaki (panelin yazdigi) post/story/reels saatlerini UTC olarak okur.
    Basinda # olan satir kapali sayilir."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".github", "workflows", "instagram.yml")
    hours = {"post": set(), "story": set(), "reels": set()}
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return hours
    names = {"0": "post", "1": "story", "2": "reels"}
    for m in re.finditer(r'^\s*(#\s*)?-\s*cron:\s*"(\d+)\s+(\S+)\s+\*\s+\*\s+\*"', text, re.M):
        if m.group(1) or m.group(2) not in names:
            continue
        for part in m.group(3).split(","):
            if "-" in part:
                a, b = part.split("-", 1)
                hours[names[m.group(2)]].update(range(int(a), int(b) + 1))
            elif part.isdigit():
                hours[names[m.group(2)]].add(int(part))
    return hours


def slot_key():
    """Bu saatin story kimligi (UTC saat)."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H")


def already_done(mode, state):
    """Zamanlanmis bir calisma, bu saatin/gunun paylasimi zaten yapildiysa tekrar etmesin."""
    if mode == "story":
        return state.get("last_story_slot") == slot_key()
    if mode == "post":
        return state.get("last_post_day") == now_tr().date().isoformat()
    return False


def due_modes(state):
    """Yedek tetikleyici: GitHub zamanlamayi atlarsa kacan paylasimi yakala."""
    hours = schedule_hours()
    h = datetime.now(timezone.utc).hour
    out = []
    if h in hours["story"] and not already_done("story", state):
        out.append("story")
    # post: bugunun post saati gectiyse ve bugun post yapilmadiysa (TR gunu ayni kalsin diye gece 21 UTC'ye kadar)
    if any(x <= h for x in hours["post"]) and h <= 20 and not already_done("post", state):
        out.append("post")
    if any(x <= h for x in hours["reels"]) and h <= 20:
        every = max(1, int(env("REELS_EVERY_DAYS", "2") or 2))
        last = state.get("last_reels_day")
        today = now_tr().date()
        if not last or (today - datetime.fromisoformat(last).date()).days >= every:
            out.append("reels")
    return out


def main():
    feed_url = env("FEED_URL", required=True)
    dry = env("DRY_RUN", "0") == "1"
    mode = detect_mode()
    manual = env("MODE", "").lower() in ("post", "story", "reels")
    state = load_state()
    if mode == "auto":
        modes = due_modes(state)
        if not modes:
            print("Yedek kontrol: su an yapilmasi gereken paylasim yok (hepsi zamaninda yapilmis).")
            return
        print("Yedek kontrol: kacirilan paylasim yakalandi -> " + ", ".join(modes))
    else:
        if not manual and not dry and already_done(mode, state):
            print(f"{mode.upper()}: bu saatin/gunun paylasimi zaten yapilmis; atlandi.")
            return
        modes = [mode]
    ig_user = token = None
    if not dry:
        ig_user = env("IG_USER_ID", required=True)
        token = env("ACCESS_TOKEN", required=True)

    print(f"XML indiriliyor: {feed_url}")
    products = parse_feed(http_get(feed_url, timeout=120))
    print(f"{len(products)} urun satiri okundu.")
    if not products:
        sys.exit("HATA: XML'de urun bulunamadi. Linkin Facebook/Meta urun XML'i oldugunu kontrol edin.")

    STATE_REF["state"] = state
    load_site_categories(state, products)
    state["categories"] = category_list(products)
    state["codes"] = code_list(products)
    if dry:
        state["preview"] = []
    errors = []
    for m in modes:
        try:
            err = run_mode(m, products, state, dry, manual, ig_user, token)
        except Exception as e:            # bir tur hata verirse digeri yine denensin
            err = f"{m.upper()} hatasi: {e}"
        if err:
            print("HATA: " + err)
            errors.append(err)
            if not dry:
                state["last_error"] = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                       "mode": m, "message": err[:500]}
        elif not dry:
            state.pop("last_error", None)
        save_state(state)
    if errors and len(errors) == len(modes):
        sys.exit("HATA: " + " | ".join(errors))


def run_mode(mode, products, state, dry, manual, ig_user, token):
    """Tek bir turu (post / story / reels) calistirir. Hata metni ya da None dondurur."""
    print(f"\n===== Calisma turu: {mode.upper()}" + (" (test)" if dry else "") + " =====")
    k = KEYS[mode]
    if mode == "reels":
        every = max(1, int(env("REELS_EVERY_DAYS", "2") or 2))
        last = state.get("last_reels_day")
        today = now_tr().date()
        if not manual and last:
            gap = (today - datetime.fromisoformat(last).date()).days
            if gap < every:
                print(f"Reels {every} gunde bir paylasiliyor; son Reels {gap} gun once. Bugun atlandi.")
                return None
        done = run_reels(products, state, dry, ig_user, token)
        if done and not dry:
            state["last_reels_day"] = today.isoformat()
        if not done:
            return "Reels icin uygun urun bulunamadi."
        print(f"Bitti: Reels ({done} urun).")
        return None
    per_run = 1 if mode == "story" else int(env("POSTS_PER_RUN", "1"))
    also_story = mode == "post" and env("POST_STORY", "0") == "1"
    done = 0
    for attempt in range(2):
        candidates = pick_candidates(products, state, mode)
        print(f"Paylasilabilecek aday urun grubu: {len(candidates)}")
        done = post_from(candidates, state, mode, per_run, dry, also_story, ig_user, token)
        if done or dry or not state.get(k["posted"]):
            break
        print("Kalan urunlerde uygun gorsel yok; liste sifirlaniyor ve basa donuluyor.")
        state[k["posted"]] = []
    if done == 0:
        return "Paylasilabilecek uygun urun bulunamadi (gorsel formati/orani loglarda)."
    if not dry:
        if mode == "story":
            state["last_story_slot"] = slot_key()
        else:
            state["last_post_day"] = now_tr().date().isoformat()
    print(f"Bitti: {done} urun islendi.")
    return None


def post_from(candidates, state, mode, per_run, dry, also_story, ig_user, token):
    k = KEYS[mode]
    done = 0
    for p in candidates:
        if done >= per_run:
            break
        image = choose_story_image(p) if mode == "story" else choose_image(p)
        if not image:
            mark_skipped(state, k["skipped"], p, "uygun gorsel yok")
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
        if mode == "story" and price_test_variant():
            info["variant"] = price_test_variant()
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
                    info["story_media_id"] = sid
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
