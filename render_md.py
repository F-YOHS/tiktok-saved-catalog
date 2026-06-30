#!/usr/bin/env python3
"""Рендер catalog.json -> catalog.md, сгруппировано по категориям."""
import json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(ROOT, "catalog.json")))

def category(c):
    t = c["тема"]
    if t.startswith("github-подборка"): return "🔥 Подборки опенсорс / GitHub-проектов"
    if t.startswith("сайты"):           return "🌐 Полезные сайты и сервисы"
    if t.startswith("PC"):              return "💻 PC-приложения"
    if t.startswith("VPN"):             return "🔒 VPN / обход блокировок"
    if "Claude" in t or t.startswith("AI"): return "🤖 AI / Claude Code"
    return "📚 Прочее / обучение"

ORDER = ["🔥 Подборки опенсорс / GitHub-проектов","🌐 Полезные сайты и сервисы",
         "🤖 AI / Claude Code","💻 PC-приложения","🔒 VPN / обход блокировок","📚 Прочее / обучение"]

groups = {}
for c in cat:
    groups.setdefault(category(c), []).append(c)

out = []
out.append("# 📥 Каталог сохранённых TikTok\n")
out.append(f"Разобрано **{len(cat)}** роликов "
           f"({sum(1 for c in cat if c['type']=='video')} видео + "
           f"{sum(1 for c in cat if c['type']=='photo')} photo-каруселей) · "
           f"**{sum(len(c['проекты']) for c in cat)}** проектов/сайтов извлечено.\n")
out.append("Метод: yt-dlp + tikwm (скачивание) · whisper (речь) · vision/OCR со слайдов и кадров.\n")
out.append("\n---\n")

for cat_name in ORDER:
    items = groups.get(cat_name, [])
    if not items: continue
    out.append(f"\n## {cat_name}  ·  {len(items)}\n")
    for c in sorted(items, key=lambda x: x["author"]):
        head = f"@{c['author']}"
        if c["type"] == "photo":
            head += "  🖼️"
        out.append(f"\n### {head} — {c['суть']}")
        if c["url"]:
            out.append(f"\n🔗 {c['url']}")
        if c["проекты"]:
            out.append("\n")
            for p in c["проекты"]:
                out.append(f"- {p}")
        # транскрипт ценен только для видео (у photo это музыка/галлюцинации whisper)
        if c["transcript"] and c["type"] == "video":
            tr = c["transcript"].replace("\n", " ").strip()
            if len(tr) > 400: tr = tr[:400] + "…"
            out.append(f"\n> 🎙️ {tr}")
        out.append("")

# Сводный список всех GitHub-репозиториев (уник)
import re
repos = set()
for c in cat:
    for p in c["проекты"]:
        m = re.match(r"^([A-Za-z0-9._-]+/[A-Za-z0-9._-]+)", p)
        if m and "/" in m.group(1) and "." not in m.group(1).split("/")[0][:4] or (m and "/" in m.group(1)):
            repos.add(m.group(1))
out.append("\n---\n")
out.append(f"\n## 📦 Все GitHub-репозитории одним списком ({len(repos)})\n")
for r in sorted(repos, key=str.lower):
    out.append(f"- https://github.com/{r}")

open(os.path.join(ROOT, "catalog.md"), "w", encoding="utf-8").write("\n".join(out))
print("catalog.md готов:", len(open(os.path.join(ROOT,'catalog.md'),encoding='utf-8').read()), "символов")
print("уник GitHub-репо:", len(repos))
