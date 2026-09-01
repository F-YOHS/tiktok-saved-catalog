#!/usr/bin/env bash
# Автообработка: вызывается systemd-path-юнитом при изменении файла со ссылками на рабочем столе.
# Берёт новые TikTok-ссылки + новые mp4 из gallery/, гонит весь пайплайн, пересобирает index.html.
# Скачивание ссылок требует интернета; обработка gallery/ (whisper+OCR) работает офлайн.
set -uo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"

DESKTOP_FILE="${1:-$HOME/Рабочий стол/tiktok-ссылки.txt}"
LOG="watch.log"

# не запускать две копии разом
exec 9>/tmp/tiktok-parse.lock
flock -n 9 || { echo "$(date '+%F %T') занято, пропуск" >> "$LOG"; exit 0; }

log(){ echo "$(date '+%F %T') $*" >> "$LOG"; }

log "=== старт (триггер: $DESKTOP_FILE) ==="

# 1) собрать новые tiktok-ссылки из файла рабочего стола в urls.txt (дедуп, порядок сохраняем)
before=$(wc -l < urls.txt 2>/dev/null || echo 0)
if [ -f "$DESKTOP_FILE" ]; then
  { cat urls.txt 2>/dev/null; grep -oE 'https?://[^ ]*tiktok\.com[^ ]*' "$DESKTOP_FILE"; } \
    | awk 'NF && !seen[$0]++' > urls.txt.tmp && mv urls.txt.tmp urls.txt
fi
after=$(wc -l < urls.txt 2>/dev/null || echo 0)
log "ссылок: было $before, стало $after (новых: $((after-before)))"

ran=0
# 2) если появились новые ссылки - резолвим + качаем (нужен интернет)
if [ "$after" -gt "$before" ]; then
  if ping -c1 -W2 1.1.1.1 >/dev/null 2>&1; then
    log "скачивание новых (tikwm)…"
    python3 resolve_tikwm.py >> "$LOG" 2>&1
    ran=1
  else
    log "НЕТ интернета — новые ссылки скачаю при следующем триггере с сетью"
  fi
fi

# 3) обработать всё, что ещё не обработано (видео + gallery) - локально, офлайн
newfiles=$(ls videos/*.mp4 gallery/*.mp4 gallery/*.mov 2>/dev/null | wc -l)
done_cnt=$(ls -d work/*/.done 2>/dev/null | wc -l)
if [ "$newfiles" -ne "$done_cnt" ]; then
  log "обработка (whisper+кадры) новых файлов…"
  ./ingest.sh videos  >> "$LOG" 2>&1
  ./ingest.sh gallery >> "$LOG" 2>&1
  ran=1
fi

# 4) пересборка каталога и сайта (быстро, локально)
if [ "$ran" -eq 1 ]; then
  python3 build_catalog.py >> "$LOG" 2>&1
  python3 render_md.py    >> "$LOG" 2>&1
  python3 build_site.py   >> "$LOG" 2>&1
  log "готово: index.html пересобран ($(ls work/ | wc -l) роликов)"
else
  log "новых данных нет — пропуск пересборки"
fi
log "=== конец ==="
