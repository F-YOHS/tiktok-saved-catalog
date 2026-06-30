#!/usr/bin/env python3
"""Добивает через tikwm всё, что yt-dlp не взял (в основном photo-карусели).
Качает play-mp4 (слайдшоу с музыкой) в videos/ + sidecar .meta.json с описанием."""
import urllib.request, urllib.parse, json, os, time, sys, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(ROOT, "videos")
os.makedirs(VID, exist_ok=True)

# id уже скачанных yt-dlp видео — чтобы не дублировать
have = set()
for f in glob.glob(os.path.join(VID, "*.mp4")):
    m = re.search(r"__(\d+)\.mp4$", f)
    if m: have.add(m.group(1))
print(f"уже есть видео: {len(have)}")

def api(url):
    a = "https://www.tikwm.com/api/?hd=1&url=" + urllib.parse.quote(url)
    req = urllib.request.Request(a, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=40))

def dl(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())

urls = [l.strip() for l in open(os.path.join(ROOT, "urls.txt")) if l.strip()]
ok = skip = fail = 0
for i, u in enumerate(urls, 1):
    try:
        d = api(u)
        data = d.get("data") or {}
        if d.get("code") != 0 or not data:
            print(f"[{i}/{len(urls)}] FAIL api: {d.get('msg')}  {u}")
            fail += 1; time.sleep(1.2); continue
        vid = str(data.get("id") or data.get("aweme_id") or "")
        author = (data.get("author") or {}).get("unique_id") or "unknown"
        if vid in have:
            print(f"[{i}/{len(urls)}] skip (есть видео): {author}__{vid}")
            skip += 1; time.sleep(1.0); continue
        is_photo = bool(data.get("images"))
        meta = {
            "id": vid, "author": author,
            "title": data.get("title") or "",
            "url": u,
            "type": "photo" if is_photo else "video",
            "images_count": len(data.get("images") or []),
            "music": (data.get("music_info") or {}).get("title"),
            "duration": data.get("duration"),
        }
        base = os.path.join(VID, f"{author}__{vid}")
        # play = mp4 (для photo это слайдшоу с музыкой)
        play = data.get("play") or data.get("hdplay") or data.get("wmplay")
        if play:
            dl(play, base + ".mp4")
        # сохраним и сами картинки photo (на случай если слайдшоу-mp4 без них)
        imgs = data.get("images") or []
        if imgs:
            idir = base + "_images"; os.makedirs(idir, exist_ok=True)
            for j, im in enumerate(imgs, 1):
                try: dl(im, os.path.join(idir, f"slide_{j:02d}.jpg"))
                except Exception: pass
            meta["images_dir"] = idir
        json.dump(meta, open(base + ".meta.json", "w"), ensure_ascii=False, indent=2)
        have.add(vid)
        print(f"[{i}/{len(urls)}] OK {meta['type']:5s} {author}__{vid}  imgs={meta['images_count']}  «{meta['title'][:50]}»")
        ok += 1
    except Exception as e:
        print(f"[{i}/{len(urls)}] FAIL {type(e).__name__}: {e}  {u}")
        fail += 1
    time.sleep(1.3)  # tikwm rate limit

print(f"\nИТОГ: ok={ok} skip={skip} fail={fail}")
