# -*- coding: utf-8 -*-
"""Yorum yapana ve story'ye mesaj yazana urun linkini DM ile gonderir.

Ayarlar (GitHub Variables), ikisi de varsayilan KAPALI:
  AUTO_COMMENT_LINK=1   gonderi/reels yorumuna DM + kisa acik cevap
  AUTO_STORY_LINK=1     story'ye yazilan mesaja DM
  PAGE_ID               Instagram'a bagli Facebook sayfasinin kimligi
Istege bagli metinler: DM_TEXT ({link} icerir), COMMENT_REPLY_TEXT
"""
import hashlib, hmac, json, os
from datetime import datetime, timedelta, timezone

from bot import env, graph, load_state

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "replied.json")
DM_TEXT = "Merhaba! İlgilendiğiniz ürünün linki: {link}"
REPLY_TEXT = "Ürün linkini DM'den gönderdik 💌"


def when(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S%z")


def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save(data):
    data["done"] = data.get("done", [])[-3000:]
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


def links_by_media(history, kinds):
    out = {}
    for h in history:
        links = [x for x in h.get("links") or [h.get("link")] if x]
        if not links:
            continue
        if h.get("type") in kinds and h.get("media_id"):
            out[h["media_id"]] = (links, h.get("at", ""))
        if "story" in kinds and h.get("story_media_id"):
            out[h["story_media_id"]] = (links, h.get("at", ""))
    return out


class Sender:
    def __init__(self, ig_user, token, page_id, page_token, data):
        self.ig_user, self.token = ig_user, token
        self.page_id, self.page_token, self.data = page_id, page_token, data
        self.done = set(data.setdefault("done", []))

    def key(self, *parts):
        # depo herkese acik olabilir: kisi kimligi dosyaya acik yazilmaz
        return hmac.new(self.token.encode(), "|".join(parts).encode(), hashlib.sha256).hexdigest()[:24]

    def mark(self, k):
        self.done.add(k)
        self.data["done"].append(k)
        save(self.data)

    def dm(self, recipient, links):
        text = env("DM_TEXT", DM_TEXT).replace("{link}", "\n".join(links))
        graph("POST", f"{self.page_id}/messages", {
            "recipient": json.dumps(recipient), "message": json.dumps({"text": text}),
            "access_token": self.page_token})


def comments(s, history, since):
    limit = datetime.now(timezone.utc) - timedelta(days=7)
    sent = 0
    for media, (links, at) in links_by_media(history, ("post", "reels")).items():
        if not at or datetime.fromisoformat(at) < limit - timedelta(days=21):
            continue                       # 4 haftadan eski paylasimlara bakilmaz
        try:
            rows = graph("GET", f"{media}/comments", {
                "fields": "id,timestamp,from", "limit": "50", "access_token": s.token}).get("data", [])
        except RuntimeError as e:
            print(f"Yorumlar okunamadi: {e}")
            continue
        for c in rows:
            who = (c.get("from") or {}).get("id", "")
            t = when(c["timestamp"])
            if not who or who == s.ig_user or t < max(since, limit):
                continue
            k = s.key("c", who, media)     # kisi basina gonderi basina tek DM
            if k in s.done:
                continue
            try:
                s.dm({"comment_id": c["id"]}, links)
            except RuntimeError as e:
                print(f"Yoruma DM gonderilemedi: {e}")
                continue
            s.mark(k)
            sent += 1
            try:
                graph("POST", f"{c['id']}/replies", {
                    "message": env("COMMENT_REPLY_TEXT", REPLY_TEXT), "access_token": s.token})
            except RuntimeError as e:
                print(f"Acik yorum cevabi yazilamadi: {e}")
    print(f"Yorum: {sent} kisiye link gonderildi.")


def story_messages(s, history, since):
    limit = datetime.now(timezone.utc) - timedelta(hours=23)
    stories = links_by_media(history, ("story",))
    sent = 0
    chats = graph("GET", f"{s.page_id}/conversations", {
        "platform": "instagram", "fields": "updated_time,messages.limit(5){id,created_time}",
        "limit": "25", "access_token": s.page_token}).get("data", [])
    for chat in chats:
        if when(chat["updated_time"]) < limit:
            continue
        for m in (chat.get("messages") or {}).get("data", []):
            if when(m["created_time"]) < max(since, limit) or s.key("m", m["id"]) in s.done:
                continue
            info = graph("GET", m["id"], {"fields": "from,story", "access_token": s.page_token})
            who = (info.get("from") or {}).get("id", "")
            story = ((info.get("story") or {}).get("reply_to") or {}).get("id", "")
            if not story or not who or who == s.ig_user:
                s.mark(s.key("m", m["id"]))
                continue
            if story not in stories:
                print(f"Story {story} paylasim gecmisinde bulunamadi.")
                s.mark(s.key("m", m["id"]))
                continue
            k = s.key("s", who, story)     # kisi basina story basina tek DM
            if k not in s.done:
                s.dm({"id": who}, stories[story][0])
                s.mark(k)
                sent += 1
            s.mark(s.key("m", m["id"]))
    print(f"Story: {sent} kisiye link gonderildi.")


def main():
    do_c = env("AUTO_COMMENT_LINK", "0") == "1"
    do_s = env("AUTO_STORY_LINK", "0") == "1"
    if not (do_c or do_s) or env("DRY_RUN", "0") == "1":
        print("Otomatik link kapali.")
        return
    ig_user = env("IG_USER_ID", required=True)
    token = env("ACCESS_TOKEN", required=True)
    page_id = env("PAGE_ID", required=True)
    try:
        page_token = graph("GET", page_id, {"fields": "access_token", "access_token": token}).get("access_token", token)
    except RuntimeError:
        page_token = token
    data = load()
    # acildigi andan onceki yorum/mesajlara toplu DM atilmaz
    data.setdefault("since", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    save(data)
    since = datetime.fromisoformat(data["since"])
    sender = Sender(ig_user, token, page_id, page_token, data)
    history = load_state().get("history", [])
    for on, job in ((do_c, comments), (do_s, story_messages)):
        if on:
            try:
                job(sender, history, since)
            except RuntimeError as e:
                print(f"HATA: {e}")


if __name__ == "__main__":
    main()
