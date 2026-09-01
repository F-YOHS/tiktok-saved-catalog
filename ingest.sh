#!/usr/bin/env bash
# Первый этап пайплайна: из ссылок и локальных видео собирает по папке на ролик
# с расшифровкой звука и кадрами. Разбор кадров и сборка каталога идут дальше,
# в build_catalog.py.
#
# Режимы:
#   ./ingest.sh urls      скачать всё из urls.txt и обработать
#   ./ingest.sh gallery   обработать mp4, уже лежащие в gallery/
#   ./ingest.sh all       и то, и другое
#
# Модель распознавания переопределяется переменной: WHISPER_MODEL=medium ./ingest.sh all
set -euo pipefail
cd "$(dirname "$0")"

WHISPER_MODEL="${WHISPER_MODEL:-small}"
FRAMES_PER_VID="${FRAMES_PER_VID:-6}"   # равномерные кадры для распознавания текста
PATH="$HOME/.local/bin:$PATH"

log(){ printf '\033[36m[ingest]\033[0m %s\n' "$*"; }

download_urls(){
  [ -s urls.txt ] || { log "urls.txt пуст, добавьте туда ссылки"; return 0; }
  log "downloading URLs -> videos/"
  # -j сохраняет подпись и автора в .info.json
  yt-dlp -i --no-warnings \
    -o 'videos/%(uploader)s__%(id)s.%(ext)s' \
    --write-info-json --no-write-playlist-metafiles \
    -a urls.txt || log "some URLs failed (continuing)"
}

process_one(){
  local vid="$1" src="$2"
  local base id work
  id="$(basename "$vid")"; id="${id%.*}"
  work="work/$id"
  mkdir -p "$work"
  [ -f "$work/.done" ] && { log "skip (done): $id"; return 0; }
  log "process: $id"

  # technical meta
  ffprobe -v quiet -print_format json -show_format -show_streams "$vid" > "$work/probe.json" 2>/dev/null || true

  # метаданные: приоритет tikwm .meta.json, затем yt-dlp .info.json
  local info="${vid%.*}.info.json"
  local tmeta="${vid%.*}.meta.json"
  if [ -f "$tmeta" ]; then
    cp "$tmeta" "$work/meta.json"
  elif [ -f "$info" ]; then
    jq -r '{id:.id, uploader:.uploader, title:.title, description:.description, url:.webpage_url, duration:.duration, like_count:.like_count, upload_date:.upload_date}' \
      "$info" > "$work/meta.json" 2>/dev/null || echo '{}' > "$work/meta.json"
  else
    printf '{"id":"%s","source":"%s"}\n' "$id" "$src" > "$work/meta.json"
  fi

  # audio -> transcript (skip if video has no audio stream)
  if ffprobe -v quiet -show_streams "$vid" | grep -q codec_type=audio; then
    ffmpeg -y -v error -i "$vid" -ac 1 -ar 16000 "$work/audio.wav" 2>/dev/null || true
    if [ -f "$work/audio.wav" ]; then
      log "  transcribe ($WHISPER_MODEL)"
      whisper-ctranslate2 "$work/audio.wav" --model "$WHISPER_MODEL" \
        --output_format txt --output_dir "$work" --verbose False >/dev/null 2>&1 \
        && mv "$work/audio.txt" "$work/transcript.txt" 2>/dev/null || echo "(transcription failed)" > "$work/transcript.txt"
    fi
  else
    echo "(no audio track)" > "$work/transcript.txt"
  fi

  # кадры для OCR: текст на экране и слайды
  local dur
  dur="$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$vid" 2>/dev/null | cut -d. -f1)"
  [ -z "${dur:-}" ] && dur=0
  if [ "$dur" -gt 0 ]; then
    local step=$(( dur / (FRAMES_PER_VID+1) )); [ "$step" -lt 1 ] && step=1
    for i in $(seq 1 "$FRAMES_PER_VID"); do
      ffmpeg -y -v error -ss $(( step*i )) -i "$vid" -frames:v 1 \
        -vf "scale=480:-1" "$work/frame_$(printf '%02d' "$i").jpg" 2>/dev/null || true
    done
  else
    ffmpeg -y -v error -i "$vid" -vf "fps=1,scale=480:-1" -frames:v "$FRAMES_PER_VID" \
      "$work/frame_%02d.jpg" 2>/dev/null || true
  fi

  touch "$work/.done"
  log "  ready: $work  (frames=$(ls "$work"/frame_*.jpg 2>/dev/null | wc -l))"
}

run(){
  local mode="$1"
  if [ "$mode" = urls ] || [ "$mode" = all ]; then download_urls; fi
  if [ "$mode" = urls ] || [ "$mode" = all ] || [ "$mode" = videos ]; then
    for v in videos/*.mp4 videos/*.webm; do [ -e "$v" ] && process_one "$v" url; done
  fi
  if [ "$mode" = gallery ] || [ "$mode" = all ]; then
    for v in gallery/*.mp4 gallery/*.mov gallery/*.webm; do [ -e "$v" ] && process_one "$v" gallery; done
  fi
  log "Готово. Папки роликов лежат в work/"
}

run "${1:-all}"
