#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает index.html (самодостаточный) из catalog.json + META (описания/ссылки/категории).
Источники (в каком ролике встречается проект) подтягиваются автоматически из catalog.json."""
import json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(ROOT, "catalog.json")))

# подробные русские описания
import importlib.util
_spec = importlib.util.spec_from_file_location("details", os.path.join(ROOT, "details.py"))
_d = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_d)
DETAILS = _d.DETAILS

CATS = {  # код -> (метка, порядок)
 "ai":"AI / Агенты", "self":"Self-hosted", "dev":"Разработка", "sec":"Безопасность",
 "win":"Windows", "linux":"Linux", "media":"Медиа", "web":"Сайты / Веб", "prod":"Продуктивность",
 "video":"Видео-обзоры",
}

# META: ключ -> (описание, категория, прямая_ссылка|"" => github автоген если "owner/repo")
M = {
 # --- проекты недели (github_radar) ---
 "Alishahtyari/free-claude-code":("Прокси для бесплатного доступа к Claude Code через Anthropic API","ai",""),
 "huggingface/ml-intern":("AI-агент ML-инженер: читает статьи, пишет и запускает код обучения моделей","ai",""),
 "ZAnzu/hackingtool":("Меню инструментов для пентеста: SQLmap, Nmap, фишинг, Wi-Fi-атаки","sec",""),
 "Fincept-Corporation/FinceptTerminal":("Бесплатный аналог Bloomberg Terminal: аналитика, 100+ источников, 16 брокеров","dev",""),
 "CJackHwang/ds2api":("Оборачивает веб-DeepSeek в API формата OpenAI/Claude","ai",""),
 "AIDC-AI/Pixelle-Video":("AI-генерация видео локально через ComfyUI (текст → ролик)","ai",""),
 "trycua/cua":("Инфраструктура для AI-агентов: управление компьютером (macOS/Linux/Windows)","ai",""),
 "HKUDS/DeepTutor":("AI-репетитор: грузишь PDF → отвечает на вопросы и объясняет визуально","ai",""),
 "siddharthvadern/openscreen":("Опенсорс-запись экрана (альтернатива Screen Studio)","media",""),
 "google-ai-edge/LiteRT-LM":("Запуск LLM прямо на устройстве (Android/iOS/Windows/Linux/Mac)","ai",""),
 # --- Windows ---
 "massgravel/Microsoft-Activation-Scripts":("Активация Windows и Office (HWID, KMS38), одной командой","win",""),
 "ChrisTitusTech/winutil":("PowerShell-утилита: деблоат, твики, установка софта в один клик","win",""),
 "AutoHotkey/AutoHotkey":("Скриптовый язык автоматизации Windows: макросы, ремап клавиш","win",""),
 "Open-Shell/Open-Shell-Menu":("Классическое меню «Пуск» для Windows 10/11","win",""),
 "ramensoftware/windhawk":("Платформа модов программ и интерфейса Windows","win",""),
 "fxsound/fxsound-app":("Системный аудиопроцессор: улучшает звук поверх любых колонок","win",""),
 "sabrogden/Ditto":("Менеджер истории буфера обмена (текст, картинки, файлы)","win",""),
 "ntdevlabs/tiny11builder":("Скрипт: облегчённый ISO Windows 11 без bloatware и телеметрии","win",""),
 "super-productivity/super-productivity":("Таск-менеджер с таймером, трекингом, интеграцией Jira/GitHub","prod",""),
 "Flow-Launcher/Flow.Launcher":("Быстрый лаунчер приложений/файлов для Windows, 100+ плагинов","win",""),
 # --- Linux ---
 "ohmyzsh/ohmyzsh":("Фреймворк конфигурации Zsh: темы, плагины, автодополнение","linux",""),
 "neovim/neovim":("Современный форк Vim с LSP и экосистемой плагинов","dev",""),
 "tmux/tmux":("Терминальный мультиплексор: панели, вкладки, сохранение сессий","linux",""),
 "bottlesdevs/Bottles":("Запуск Windows-приложений на Linux через Wine с удобным GUI","linux",""),
 "elkowar/eww":("Кастомные виджеты рабочего стола Linux для любого WM","linux",""),
 "HyDE-Project/HyDE":("Готовый набор конфигов Hyprland (красивое окружение в один скрипт)","linux",""),
 "brndnmtthws/conky":("Системный монитор на рабочем столе: CPU/RAM/сеть в виджетах","linux",""),
 "linuxmint/timeshift":("Снимки системы и откат к прошлому состоянию (BTRFS/rsync)","linux",""),
 "Almamu/linux-wallpaperengine":("Анимированные обои из Wallpaper Engine на Linux","linux",""),
 "pwr-Solaar/Solaar":("Менеджер устройств Logitech на Linux (мыши, клавиатуры)","linux",""),
 # --- опенсорс #1 ---
 "ajayyy/SponsorBlock":("Автопропуск спонсорских вставок в YouTube (краудсорс-метки)","web",""),
 "arkenfox/user.js":("Готовый user.js для максимальной приватности Firefox","sec",""),
 "brave/brave-browser":("Браузер на Chromium с блокировкой рекламы/трекеров, Tor-вкладки","web",""),
 "spicetify/cli":("Кастомизация десктоп-Spotify: темы, плагины, скрытые функции","media",""),
 "ossdocumentscanner/OSS-DocumentScanner":("Сканер документов для Android: края, фильтры, OCR, PDF","prod",""),
 "SteamClientHomebrew/Millennium":("Кастомизация клиента Steam: темы и плагины","prod",""),
 "Vendicated/Vencord":("Кастомизация Discord: плагины и темы прямо в клиент","prod",""),
 "vial-kb/vial-gui":("Перепрошивка и настройка клавиатур QMK/VIA (раскладка, макросы)","dev",""),
 "cmus/cmus":("Минималистичный музыкальный плеер для терминала","media",""),
 "sxyazi/yazi":("Быстрый файловый менеджер для терминала на Rust","linux",""),
 # --- опенсорс #2 ---
 "imputnet/helium":("Браузер на Chromium без Google и телеметрии, со встроенным uBlock Origin","web",""),
 "BetterDiscord/BetterDiscord":("Мод Discord: плагины и темы","prod",""),
 "nekename/OpenDeck":("Опенсорс-альтернатива Elgato Stream Deck","prod",""),
 "wozniakpawel/PairPods":("macOS: вывод звука на несколько Bluetooth-устройств одновременно","media",""),
 "webadderallorg/Recordly":("Запись экрана с автозумом и стильными фонами (альт Screen Studio)","media",""),
 "browser-use/browser-harness":("AI-агент управляет реальным браузером (клики, формы, задачи)","ai",""),
 "tonhowt/omniget":("Загрузчик медиа: YouTube, Instagram, TikTok и 1000+ сайтов","media",""),
 "rzru/nightingale":("Превращает песни в MP3 + транскрипт текста через Whisper","media",""),
 "shiyu-coder/Kronos":("Опенсорс языковая модель для финансовых свечей (OHLCV)","ai",""),
 "SigNoz/signoz":("Self-hosted мониторинг: логи, метрики, трейсы (альт Datadog/New Relic)","self",""),
 # --- опенсорс #3 ---
 "OISF/suricata":("Движок обнаружения и блокировки сетевых атак (IDS/IPS)","sec",""),
 "istio/istio":("Service mesh для Kubernetes: трафик и метрики между сервисами","dev",""),
 "DevToys-app/DevToys":("Десктоп-набор 30+ мини-инструментов разработчика (конвертеры, хеши)","dev",""),
 "cheahjs/free-llm-api-resources":("Список бесплатных LLM API: OpenRouter, Groq, Google AI Studio","ai",""),
 "h4ck3r0day/obscura":("Headless-браузер на Rust для парсинга (лёгкая замена headless Chrome)","dev",""),
 "DefGuard/defguard":("Self-hosted VPN на WireGuard с SSO/MFA и десктоп-клиентом","self",""),
 "keveri1024/015":("Self-hosted временный обмен файлами (альтернатива Firefox Send)","self",""),
 "smol-machines/smolvm":("CLI: лёгкие виртуалки c sub-second стартом, без Docker daemon","dev",""),
 "stablyai/orca":("Десктоп-оркестратор нескольких AI-агентов (Claude/Codex/OpenCode) + git worktrees","ai",""),
 "processone/ejabberd":("Масштабируемый сервер сообщений на Erlang (XMPP/MQTT/SIP)","self",""),
 # --- self-hosted ---
 "mastodon/mastodon":("Своя соцсеть на своём сервере (как X, но без центра и модерации)","self",""),
 "TryGhost/Ghost":("Платформа блогов и платных рассылок (альт WordPress) + SEO","self",""),
 "pocketbase/pocketbase":("Backend в одном бинарнике: SQLite БД, файлы, auth и REST API","dev",""),
 "photoprism/photoprism":("Self-hosted Google Photos с AI-распознаванием лиц и объектов","self",""),
 "monicahq/monica":("Личная CRM: контакты, отношения, напоминания о важных событиях","prod",""),
 "janeczku/calibre-web":("Веб-интерфейс библиотеки Calibre: читать и качать книги из браузера","media",""),
 "navidrome/navidrome":("Лёгкий self-hosted стриминг музыки (Subsonic API)","media",""),
 "FreshRSS/FreshRSS":("Self-hosted RSS-агрегатор с Google Reader API","self",""),
 "netdata/netdata":("Мониторинг серверов в реальном времени: CPU, RAM, сеть, диски","self",""),
 "traefik/traefik":("Реверс-прокси с авто SSL (Let's Encrypt), находит контейнеры сам","dev",""),
 # --- находки / self-hosted ---
 "usememos/memos":("Минималистичный сервис заметок «в стиле твитов», self-hosted","self",""),
 "jellyfin/jellyfin":("Self-hosted медиасервер для фильмов и музыки (альт Plex, без подписки)","media",""),
 "Stirling-Tools/Stirling-PDF":("Self-hosted набор 50+ инструментов для PDF (OCR, сжатие, конвертация)","self",""),
 "louislam/uptime-kuma":("Self-hosted мониторинг аптайма сайтов с уведомлениями","self",""),
 "nextcloud/server":("Self-hosted облако: файлы, календарь, контакты (альт Google Drive)","self",""),
 "CorentinTh/it-tools":("200+ онлайн-утилит для разработчиков (self-hosted, без интернета)","dev",""),
 "plausible/analytics":("Self-hosted веб-аналитика (альт Google Analytics, GDPR-совместима)","self",""),
 "mermaid-js/mermaid":("Диаграммы и схемы из текста прямо в Markdown","dev",""),
 "formbricks/formbricks":("Self-hosted формы и опросы (альт Typeform/Google Forms)","self",""),
 "home-assistant/core":("Self-hosted умный дом: все устройства в одном месте, локальный контроль","self",""),
 # --- 10 мощных ---
 "tauricresearch/tradingagents":("Фреймворк AI-агентов для торговли: аналитик, трейдер, риск-менеджер","ai",""),
 "heygen-ai/hyperframes":("Создание видео из HTML, рендер через headless Chrome + FFmpeg","ai",""),
 "harry0703/MoneyPrinterTurbo":("Генерация коротких видео по ключевому слову (сценарий, озвучка, субтитры)","ai",""),
 "cloudflare/agentic-inbox":("Self-hosted почтовый клиент с AI-агентом на Cloudflare Workers","ai",""),
 "OpenBMB/VoxCPM":("TTS-система 0.5B: клонирование голоса по 30 сек аудио","ai",""),
 "reconure/flowsint":("OSINT-инструмент: связи между объектами (домены, IP, email, крипто)","sec",""),
 "addyosmani/agent-skills":("23 готовых скилла для AI-агентов разработки (спека → чеклисты → деплой)","ai",""),
 "nangohq/nango":("Платформа интеграций для продукта/агентов: 700+ API, OAuth, токены","dev",""),
 "mem0ai/mem0":("Библиотека долгосрочной памяти для AI-агентов (OpenAI/Anthropic и др.)","ai",""),
 # --- AI trending ---
 "choprateja/headroom":("Слой сжатия контекста для AI-агентов (MCP, local-first)","ai",""),
 "microsoft/markitdown":("Конвертер файлов (PDF/Word/Excel/YouTube) в Markdown для LLM","ai",""),
 "supermemoryai/supermemory":("Слой памяти для AI-агентов: хранит факты, обновляет устаревшее","ai",""),
 "affaan-m/ECC":("Система оптимизации AI-агентов: 63 скилла поверх Claude Code/Cursor/Codex","ai",""),
 "Leonxlnx/taste-skill":("Набор скиллов для AI-агентов: дизайн-правила, типографика, анимация","ai",""),
 "NousResearch/hermes":("Самоулучшающийся AI-агент: память и задачи через Telegram/Discord","ai",""),
 "mvanhorn/last30days-skill":("Скилл для AI: свежий поиск за 30 дней (Reddit, X, YouTube, HN)","ai",""),
 "EveryInc/compound-engineering-plugin":("Плагин для Claude Code/Cursor: скиллы полного цикла разработки","ai",""),
 "pbakaus/impeccable":("Скилл с 35 командами против шаблонного «AI-дизайна»","ai",""),
 # --- полезное ---
 "rustdesk/rustdesk":("Опенсорс TeamViewer/AnyDesk на Rust, можно поднять свой сервер","dev",""),
 "koala73/worldmonitor":("Дашборд мировых событий в реальном времени с AI-сводками","web",""),
 "LizardByte/Sunshine":("Self-hosted стриминг игр на любое устройство (клиент Moonlight)","media",""),
 "deepjyoti30/ytmdl":("Качает песни из YouTube в MP3 с метаданными (обложка, исполнитель)","media",""),
 "ventoy/Ventoy":("Загрузочная флешка с несколькими ISO — просто копируешь файлы","prod",""),
 "peazip/PeaZip":("Архиватор с поддержкой 200+ форматов (RAR/ZIP/7Z), замена WinRAR","win",""),
 "bleachbit/bleachbit":("Очистка системы от мусора и приватности (CCleaner опенсорс)","prod",""),
 "RsyncProject/rsync":("Синхронизация и бэкап файлов: передаёт только изменённые части","dev",""),
 "agalwood/Motrix":("Менеджер загрузок: HTTP/FTP/BitTorrent/magnet, до 10 потоков","prod",""),
 # --- anime.prodd must-know ---
 "public-apis/public-apis":("Огромная коллекция бесплатных публичных API для проектов","dev",""),
 "sindresorhus/awesome":("Легендарная коллекция awesome-листов по всем темам разработки","dev",""),
 "Chalarangelo/30-seconds-of-code":("Короткие готовые сниппеты JavaScript и Python","dev",""),
 "jlevy/the-art-of-command-line":("Глубокий гайд по работе с командной строкой","dev",""),
 "EbookFoundation/free-programming-books":("Огромная библиотека бесплатных книг по программированию","dev",""),
 # --- anime.prodd опасные ---
 "Flipper-XFW/Xtreme-Firmware":("Кастомная прошивка Flipper Zero: RFID, NFC, радио-протоколы","sec",""),
 "sherlock-project/sherlock":("Поиск аккаунтов человека по нику на сотнях сайтов","sec",""),
 "hash3liZer/evilginx2":("Фреймворк тестирования фишинга и обхода 2FA (RedTeam)","sec",""),
 "peass-ng/PEASS-ng":("Аудит безопасности Linux: поиск повышения привилегий (pentest/CTF)","sec",""),
 "laramies/theHarvester":("OSINT: сбор email, доменов и поддоменов из открытых источников","sec",""),
 # --- anime.prodd AI ---
 "langflow-ai/langflow":("Визуальный конструктор AI-агентов, RAG и LLM-workflow → API","ai",""),
 "langgenius/dify":("Платформа разработки AI-приложений полного цикла (workflow, агенты, RAG)","ai",""),
 "microsoft/autogen":("Фреймворк мультиагентных AI-систем (агенты, инструменты, код)","ai",""),
 "google-gemini/gemini-cli":("AI-агент для терминала: доступ к ФС, командам, автоматизация","ai",""),
 "browser-use/browser-use":("Фреймворк: AI-агенты работают с сайтами через настоящий браузер","ai",""),
 "All-Hands-AI/OpenHands":("Опенсорс AI-разработчик: пишет код, чинит баги, создаёт PR","ai",""),
 # --- anime.prodd self-hosted ---
 "immich-app/immich":("Self-hosted Google Photos: бэкап с телефона, распознавание лиц/объектов","self",""),
 "dani-garcia/vaultwarden":("Сервер Bitwarden на Rust: свой менеджер паролей","self",""),
 "paperless-ngx/paperless-ngx":("Управление документами: OCR, индексация, поиск по содержимому","self",""),
 # --- anime.prodd стартапы ---
 "supabase/supabase":("Опенсорс Firebase на Postgres: БД, auth, storage, edge-функции","dev",""),
 "AppFlowy-IO/AppFlowy":("Опенсорс Notion: документы, базы, задачи + AI в одном месте","prod",""),
 "calcom/cal.com":("Опенсорс Calendly: запись на встречи, интеграция с календарями","prod",""),
 "twentyhq/twenty":("Опенсорс CRM нового поколения (альтернатива Salesforce/HubSpot)","prod",""),
 "langfuse/langfuse":("Наблюдаемость LLM-приложений: трейсинг запросов, качество, стоимость","ai",""),
 "coollabsio/coolify":("Self-hosted Vercel/Heroku: деплой приложений и БД на свои серверы","self",""),
 # --- mike.mozg ---
 "byoungd/English-level-up-tips":("Структурный гайд по изучению английского для AI-инструментов","dev",""),
 "p-e-w/heretic":("Убирает цензуру/ограничения с локальных моделей автоматически","ai",""),
 "mukul975/anthropic-cybersecurity-skills":("AI-агент по кибербезу: 754 навыка (MITRE ATT&CK, NIST), форензика","sec",""),
 "hardikpandya/stop-slop":("Скилл-файл для Claude: убирает AI-паттерны и шаблонные фразы","ai",""),
 "uin1104/understand-anything":("Скилл: объясняет чужой код через интерактивный граф (Claude/Cursor/Copilot)","ai",""),
 # --- jinuuw (PC apps, прямые ссылки) ---
 "File Pilot":("Современный быстрый файловый менеджер для Windows","win","https://filepilot.tech"),
 "Lossless Cut":("Быстрая нарезка видео без перекодирования","media","https://github.com/mifi/lossless-cut"),
 "Flow Launcher":("Spotlight-лаунчер для Windows с плагинами","win","https://github.com/Flow-Launcher/Flow.Launcher"),
 "Helium":("Браузер на Chromium со встроенным адблоком","web","https://github.com/imputnet/helium"),
 "LocalSend":("AirDrop для Windows ↔ телефон: передача файлов по сети","prod","https://github.com/localsend/localsend"),
 "Windhawk":("Моддинг и кастомизация Windows","win","https://github.com/ramensoftware/windhawk"),
 # --- oceanemin (сайты) ---
 "GeoSpy":("AI определяет место по фотографии (архитектура, окружение)","sec","https://geospy.ai"),
 "Shodan":("Поисковик устройств, подключённых к интернету (камеры, серверы, IoT)","sec","https://www.shodan.io"),
 "FlightRadar24":("Отслеживание самолётов в реальном времени","web","https://www.flightradar24.com"),
 "MarineTraffic":("Отслеживание кораблей и судов в реальном времени","web","https://www.marinetraffic.com"),
 "Library of Babel":("Содержит каждый возможный текст, который мог быть написан","web","https://libraryofbabel.info"),
 "Earth Nullschool":("Интерактивная карта ветров, течений и погоды в реальном времени","web","https://earth.nullschool.net"),
 "ThisPersonDoesNotExist":("Генерирует реалистичные лица несуществующих людей","ai","https://thispersondoesnotexist.com"),
 "NUKEMAP/Nuclear Secrecy":("Моделирует радиус и последствия ядерного взрыва на карте","web","https://nuclearsecrecy.com/nukemap/"),
 "Zoom Earth":("Спутниковые снимки Земли почти в реальном времени (погода, пожары, штормы)","web","https://zoom.earth"),
 "CreepJS":("Показывает твой цифровой отпечаток браузера (трекинг без cookies)","sec","https://abrahamjuliot.github.io/creepjs/"),
 # --- omelnickiy (Claude скиллы) ---
 "Grill-Me":("Claude-скилл: интервьюирует тебя 10-15 вопросов перед задачей","ai",""),
 "Humanizer":("Claude-скилл: убирает AI-тон, длинные тире, роботизированность текста","ai",""),
 "Fact-Checker":("Claude-скилл: проверяет каждый факт перед выдачей ответа","ai",""),
 "MCP-Builder":("Claude-скилл: создаёт MCP-серверы для подключения инструментов","ai",""),
 "Prompt-Master":("Claude-скилл: реструктурирует сумбурные промпты по правилам","ai",""),
 # --- видео-проекты (mastertrapaholic / прочие) ---
 "Cobalt":("Скачивание медиа с разных платформ, чистый интерфейс","media","https://github.com/imputnet/cobalt"),
 "Screenity":("Опенсорс-запись экрана прямо в браузере","media","https://github.com/alyssaxuu/screenity"),
 "Squoosh":("Сжатие изображений в браузере (Google)","dev","https://github.com/GoogleChromeLabs/squoosh"),
 "Microsoft PowerToys":("Набор системных утилит для Windows (PowerRename, ColorPicker и др.)","win","https://github.com/microsoft/PowerToys"),
 "Upscayl":("AI-апскейл изображений (опенсорс)","media","https://github.com/upscayl/upscayl"),
 "Remotion":("Создание видео и анимаций кодом (есть как скилл для Claude Code)","dev","https://github.com/remotion-dev/remotion"),
 "devdocs.io":("Вся документация языков и популярных фреймворков в одном месте","dev","https://devdocs.io"),
 "roadmap.sh":("Роадмапы обучения навыкам: пошаговый план + источники","web","https://roadmap.sh"),
 "claude-consul":("Claude-скилл против подхалимства: объективная оценка решений","ai",""),
 "Hysteria 2":("VPN-протокол на базе QUIC: быстрый, обходит DPI РКН (нет сигнатур рукопожатий)","sec","https://github.com/apernet/hysteria"),
}

def norm(p):
    return re.split(r"\s+\(|\s+—|\s+-\s", p)[0].strip()

def direct(key):
    m = M.get(key)
    if m and m[2]:
        return m[2]
    if "/" in key and " " not in key:
        return "https://github.com/" + key
    return ""

# собрать уникальные проекты + источники
items = {}
for c in cat:
    for p in c["проекты"]:
        key = norm(p)
        d = items.setdefault(key, {"name": key, "sources": []})
        d["sources"].append({"author": c["author"], "url": c["url"], "type": c["type"]})

DATA = []
miss = []
for key, d in items.items():
    meta = M.get(key)
    if not meta:
        miss.append(key)
    desc, ccat = (meta[0], meta[1]) if meta else ("", "dev")
    # dedup источников по автору
    seen, srcs = set(), []
    for s in d["sources"]:
        k = s["author"]
        if k in seen: continue
        seen.add(k); srcs.append(s)
    DATA.append({
        "name": key,
        "url": direct(key),
        "desc": desc,
        "long": DETAILS.get(key, ""),
        "cat": ccat,
        "sources": srcs,
    })

# дедуп по прямой ссылке (Helium/Windhawk/Flow попадают и под github-именем, и под человеческим)
by_url = {}
deduped = []
for d in DATA:
    u = d["url"]
    if u and u in by_url:
        tgt = by_url[u]
        seen = {s["author"] for s in tgt["sources"]}
        for s in d["sources"]:
            if s["author"] not in seen:
                seen.add(s["author"]); tgt["sources"].append(s)
        # предпочесть github-имя (owner/repo) как каноничное
        if "/" in d["name"] and "/" not in tgt["name"]:
            tgt["name"] = d["name"]
        # не потерять описания при склейке
        if not tgt.get("long") and d.get("long"): tgt["long"] = d["long"]
        if not tgt.get("desc") and d.get("desc"): tgt["desc"] = d["desc"]
        continue
    if u:
        by_url[u] = d
    deduped.append(d)
DATA = deduped

# fallback: ролики без вычлененных проектов (новые авто-добавленные или видео-обзоры)
# показываем карточкой-роликом, чтобы они появлялись в каталоге сами, без ручного разбора
def theme_cat(t):
    if t.startswith("github"): return "dev"
    if t.startswith("сайты"): return "web"
    if "Claude" in t or t.startswith("AI"): return "ai"
    if t.startswith("PC"): return "win"
    if t.startswith("VPN"): return "sec"
    return "video"
for c in cat:
    if c["проекты"]:
        continue
    tr = (c.get("transcript") or "").strip()
    title = (c.get("title") or "").split("#")[0].strip()
    name = title[:80] if title else f"@{c['author']} — ролик"
    desc = (tr[:160] + "…") if len(tr) > 160 else (tr or title)
    long = tr if tr else (title or "Авторазбор слайдов ещё не делался — открой ролик в TikTok.")
    if c["type"] == "photo" and not tr:
        long = (title or "") + "\n\n(Карусель: подробный разбор проектов со слайдов ещё не делался.)"
    DATA.append({
        "name": name, "url": c["url"], "desc": desc, "long": long,
        "cat": theme_cat(c.get("тема","")),
        "sources": [{"author": c["author"], "url": c["url"], "type": c["type"]}],
        "raw": True,
    })

DATA.sort(key=lambda x: x["name"].lower())
# счётчики по категориям
from collections import Counter
cnt = Counter(d["cat"] for d in DATA)
cats_ordered = [(k, CATS[k], cnt[k]) for k in CATS if cnt[k]]
cats_ordered.sort(key=lambda x: -x[2])

if miss:
    print("⚠ без описания (fallback):", len(miss))
    for m_ in miss: print("   -", m_)
print(f"уникальных проектов: {len(DATA)}")

DATA_JSON = json.dumps(DATA, ensure_ascii=False)
CATS_JSON = json.dumps(cats_ordered, ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TikTok — каталог находок</title>
<style>
  :root{
    --bg:#fafaf9; --panel:#ffffff; --text:#1c1917; --muted:#78716c; --faint:#a8a29e;
    --border:#e7e5e4; --hover:#f5f5f4; --accent:#1c1917; --chip:#f5f5f4; --chipOn:#1c1917; --chipOnText:#fafaf9;
    --shadow:0 1px 2px rgba(0,0,0,.04);
  }
  html[data-theme=dark]{
    --bg:#0c0a09; --panel:#1c1917; --text:#f5f5f4; --muted:#a8a29e; --faint:#78716c;
    --border:#292524; --hover:#262321; --accent:#f5f5f4; --chip:#262321; --chipOn:#f5f5f4; --chipOnText:#0c0a09;
    --shadow:none;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif;
    line-height:1.5;-webkit-font-smoothing:antialiased;}
  a{color:inherit}
  .wrap{max-width:1120px;margin:0 auto;padding:0 20px}
  header{position:sticky;top:0;z-index:20;background:var(--bg);
    border-bottom:1px solid var(--border);padding:18px 0 14px}
  .top{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
  h1{font-size:19px;font-weight:650;margin:0;letter-spacing:-.01em}
  .sub{color:var(--muted);font-size:13px}
  .spacer{flex:1}
  .theme{cursor:pointer;border:1px solid var(--border);background:var(--panel);
    color:var(--muted);border-radius:8px;padding:6px 10px;font-size:13px}
  .theme:hover{background:var(--hover)}
  .controls{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap;align-items:center}
  .search{flex:1;min-width:220px;position:relative}
  .search input{width:100%;padding:10px 12px 10px 36px;border:1px solid var(--border);
    background:var(--panel);color:var(--text);border-radius:10px;font-size:14px;outline:none}
  .search input:focus{border-color:var(--faint)}
  .search svg{position:absolute;left:11px;top:50%;transform:translateY(-50%);color:var(--faint)}
  select{padding:10px 12px;border:1px solid var(--border);background:var(--panel);
    color:var(--text);border-radius:10px;font-size:13px;outline:none;cursor:pointer}
  .chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
  .chip{cursor:pointer;border:1px solid var(--border);background:var(--chip);color:var(--muted);
    border-radius:20px;padding:5px 12px;font-size:12.5px;user-select:none;transition:.12s;white-space:nowrap}
  .chip:hover{background:var(--hover)}
  .chip.on{background:var(--chipOn);color:var(--chipOnText);border-color:var(--chipOn)}
  .chip .n{opacity:.55;margin-left:5px;font-variant-numeric:tabular-nums}
  .count{color:var(--muted);font-size:13px;margin:18px 0 12px;display:flex;align-items:center;gap:10px}
  .reset{cursor:pointer;color:var(--faint);text-decoration:underline;font-size:12.5px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(296px,1fr));gap:12px;padding-bottom:60px}
  .card{border:1px solid var(--border);background:var(--panel);border-radius:12px;padding:14px 15px;
    box-shadow:var(--shadow);display:flex;flex-direction:column;gap:8px;transition:.12s}
  .card:hover{border-color:var(--faint)}
  .card .h{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}
  .card .name{font-weight:600;font-size:14.5px;letter-spacing:-.01em;text-decoration:none;
    display:inline-flex;align-items:center;gap:5px;word-break:break-word}
  .card .name:hover{text-decoration:underline}
  .card .name .ext{color:var(--faint);flex-shrink:0}
  .card .nolink{color:var(--text)}
  .card .desc{color:var(--muted);font-size:13px;flex:1}
  .card .foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:2px}
  .badge{font-size:11px;color:var(--faint);border:1px solid var(--border);border-radius:6px;
    padding:2px 7px;cursor:pointer;white-space:nowrap}
  .badge:hover{background:var(--hover);color:var(--muted)}
  .src{font-size:11.5px;color:var(--faint);text-align:right}
  .src a{text-decoration:none}
  .src a:hover{text-decoration:underline;color:var(--muted)}
  .copy{cursor:pointer;color:var(--faint);background:none;border:none;padding:2px;font-size:12px}
  .copy:hover{color:var(--muted)}
  .empty{text-align:center;color:var(--muted);padding:60px 0;font-size:14px}
  mark{background:#fde68a;color:inherit;border-radius:2px;padding:0 1px}
  html[data-theme=dark] mark{background:#5b4f1f}
  .card{cursor:pointer}
  .card .star{cursor:pointer;background:none;border:none;color:var(--faint);font-size:15px;padding:2px;line-height:1;flex-shrink:0}
  .card .star:hover{color:#eab308}
  .card .star.on{color:#eab308}
  .actions{display:flex;align-items:center;gap:2px;flex-shrink:0}
  /* модалка */
  .overlay{position:fixed;inset:0;background:rgba(0,0,0,.45);backdrop-filter:blur(2px);
    display:none;align-items:center;justify-content:center;z-index:50;padding:20px}
  .overlay.show{display:flex}
  .modal{background:var(--panel);border:1px solid var(--border);border-radius:16px;
    max-width:600px;width:100%;max-height:86vh;overflow:auto;padding:24px 26px;position:relative;
    box-shadow:0 20px 60px rgba(0,0,0,.25)}
  .modal .x{position:absolute;top:14px;right:16px;cursor:pointer;border:none;background:none;
    color:var(--faint);font-size:22px;line-height:1}
  .modal .x:hover{color:var(--text)}
  .modal .mcat{font-size:11.5px;color:var(--faint);border:1px solid var(--border);
    border-radius:6px;padding:2px 8px;display:inline-block;margin-bottom:10px}
  .modal h2{margin:0 0 4px;font-size:20px;letter-spacing:-.01em;padding-right:30px;word-break:break-word}
  .modal .mlong{color:var(--text);font-size:14.5px;line-height:1.62;margin:14px 0 18px;white-space:pre-wrap}
  .modal .mlong b{font-weight:650}
  .modal .nodesc{color:var(--muted);font-style:italic}
  .modal .mact{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:6px}
  .btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--border);
    background:var(--panel);color:var(--text);border-radius:9px;padding:8px 13px;font-size:13px;
    cursor:pointer;text-decoration:none}
  .btn:hover{background:var(--hover)}
  .btn.primary{background:var(--accent);color:var(--chipOnText);border-color:var(--accent)}
  .modal .msrc{color:var(--faint);font-size:12px;margin-top:14px;border-top:1px solid var(--border);padding-top:12px}
  .modal .msrc a{color:var(--muted)}
  .nav{position:absolute;bottom:18px;right:22px;display:flex;gap:6px;align-items:center}
  .nav button{border:1px solid var(--border);background:var(--panel);color:var(--muted);
    border-radius:8px;width:30px;height:30px;cursor:pointer;font-size:15px}
  .nav button:hover{background:var(--hover)}
  .nav .pos{font-size:12px;color:var(--faint);margin:0 4px;font-variant-numeric:tabular-nums}
  kbd{border:1px solid var(--border);border-bottom-width:2px;border-radius:5px;padding:0 5px;
    font-size:11px;color:var(--muted);font-family:inherit}
  footer{color:var(--faint);font-size:12px;padding:24px 0 40px;border-top:1px solid var(--border);text-align:center}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="top">
      <h1>Каталог находок из TikTok</h1>
      <span class="sub" id="stat"></span>
      <span class="spacer"></span>
      <button class="theme" id="themeBtn">◐ Тема</button>
    </div>
    <div class="controls">
      <div class="search">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg>
        <input id="q" type="search" placeholder="Поиск по названию, описанию, источнику…  ( / )" autocomplete="off">
      </div>
      <select id="sort">
        <option value="az">Название A→Я</option>
        <option value="za">Название Я→A</option>
        <option value="cat">По категории</option>
        <option value="src">По источнику</option>
      </select>
    </div>
    <div class="chips" id="chips"></div>
  </div>
</header>
<div class="wrap">
  <div class="count"><span id="count"></span><span class="reset" id="reset" hidden>сбросить фильтры</span></div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden>Ничего не найдено</div>
</div>
<footer>
  Сгенерировано из сохранённых TikTok · yt-dlp + tikwm · whisper · vision/OCR ·
  <span id="total"></span> уникальных ссылок
</footer>
<div class="overlay" id="overlay">
  <div class="modal" id="modal">
    <button class="x" id="mx" title="Закрыть (Esc)">×</button>
    <span class="mcat" id="mcat"></span>
    <h2 id="mname"></h2>
    <div class="mlong" id="mlong"></div>
    <div class="mact" id="mact"></div>
    <div class="msrc" id="msrc"></div>
    <div class="nav">
      <span class="pos" id="mpos"></span>
      <button id="mprev" title="Предыдущий (←)">‹</button>
      <button id="mnext" title="Следующий (→)">›</button>
    </div>
  </div>
</div>
<script>
const DATA = __DATA__;
const CATS = __CATS__;
const CATLABEL = Object.fromEntries(CATS.map(c=>[c[0],c[1]]));
let activeCats = new Set();
let query = "";
let showFav = false;
let favs = new Set(JSON.parse(localStorage.getItem("tt-favs")||"[]"));
let lastRows = [];
const saveFavs = ()=>localStorage.setItem("tt-favs", JSON.stringify([...favs]));

const $ = s => document.querySelector(s);
const grid = $("#grid"), empty = $("#empty");

// тема
const root = document.documentElement;
const savedTheme = localStorage.getItem("tt-theme") || (matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");
root.setAttribute("data-theme", savedTheme);
$("#themeBtn").onclick = ()=>{
  const t = root.getAttribute("data-theme")==="dark"?"light":"dark";
  root.setAttribute("data-theme", t); localStorage.setItem("tt-theme", t);
};

// чипы категорий
function renderChips(){
  const fav = `<span class="chip ${showFav?'on':''}" data-fav="1">★ Избранное<span class="n">${favs.size}</span></span>`;
  $("#chips").innerHTML = fav + CATS.map(([code,label,n])=>
    `<span class="chip ${activeCats.has(code)?'on':''}" data-c="${code}">${label}<span class="n">${n}</span></span>`
  ).join("");
  $("#chips").querySelectorAll(".chip").forEach(el=>el.onclick=()=>{
    if(el.dataset.fav){showFav=!showFav;renderChips();render();return;}
    const c = el.dataset.c;
    activeCats.has(c)?activeCats.delete(c):activeCats.add(c);
    renderChips(); render();
  });
}

function esc(s){return s.replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]))}
function hl(s){
  s = esc(s);
  if(!query) return s;
  const re = new RegExp("("+query.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+")","ig");
  return s.replace(re,"<mark>$1</mark>");
}

function render(){
  let rows = DATA.filter(d=>{
    if(showFav && !favs.has(d.name)) return false;
    if(activeCats.size && !activeCats.has(d.cat)) return false;
    if(query){
      const hay = (d.name+" "+d.desc+" "+(d.long||"")+" "+d.sources.map(s=>s.author).join(" ")).toLowerCase();
      if(!hay.includes(query)) return false;
    }
    return true;
  });
  const sort = $("#sort").value;
  rows.sort((a,b)=>{
    if(sort==="az") return a.name.toLowerCase()<b.name.toLowerCase()?-1:1;
    if(sort==="za") return a.name.toLowerCase()>b.name.toLowerCase()?-1:1;
    if(sort==="cat"){const c=(CATLABEL[a.cat]||a.cat).localeCompare(CATLABEL[b.cat]||b.cat);return c||(a.name.toLowerCase()<b.name.toLowerCase()?-1:1);}
    if(sort==="src"){const c=a.sources[0].author.localeCompare(b.sources[0].author);return c||(a.name.toLowerCase()<b.name.toLowerCase()?-1:1);}
    return 0;
  });

  lastRows = rows;
  grid.innerHTML = rows.map(d=>{
    const nameHtml = d.url
      ? `<a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${hl(d.name)}<svg class="ext" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 17L17 7M17 7H8M17 7v9"/></svg></a>`
      : `<span class="name nolink">${hl(d.name)}</span>`;
    const srcs = d.sources.map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noopener">@${esc(s.author)}</a>`).join(", ");
    const copyBtn = d.url ? `<button class="copy" title="Копировать ссылку" data-u="${esc(d.url)}">⧉</button>` : "";
    const onf = favs.has(d.name);
    const star = `<button class="star ${onf?'on':''}" data-k="${esc(d.name)}" title="В избранное">${onf?'★':'☆'}</button>`;
    return `<div class="card" data-k="${esc(d.name)}" title="Подробнее">
      <div class="h">${nameHtml}<span class="actions">${copyBtn}${star}</span></div>
      <div class="desc">${hl(d.desc||"—")}</div>
      <div class="foot">
        <span class="badge" data-c="${d.cat}">${CATLABEL[d.cat]||d.cat}</span>
        <span class="src">${srcs}</span>
      </div>
    </div>`;
  }).join("");

  grid.querySelectorAll(".card").forEach(el=>el.addEventListener("click",e=>{
    if(e.target.closest("a,.copy,.star,.badge")) return;
    openModal(el.dataset.k);
  }));
  grid.querySelectorAll(".badge").forEach(el=>el.onclick=(e)=>{
    e.stopPropagation(); activeCats=new Set([el.dataset.c]); showFav=false; renderChips(); render();
  });
  grid.querySelectorAll(".copy").forEach(el=>el.onclick=(e)=>{
    e.stopPropagation(); navigator.clipboard.writeText(el.dataset.u); el.textContent="✓"; setTimeout(()=>el.textContent="⧉",1000);
  });
  grid.querySelectorAll(".star").forEach(el=>el.onclick=(e)=>{
    e.stopPropagation(); toggleFav(el.dataset.k);
  });

  empty.hidden = rows.length>0;
  $("#count").textContent = `Показано ${rows.length} из ${DATA.length}`;
  $("#reset").hidden = !(query || activeCats.size || showFav);
}

$("#q").addEventListener("input",e=>{query=e.target.value.trim().toLowerCase();render()});
$("#sort").addEventListener("change",render);
$("#reset").onclick=()=>{query="";activeCats.clear();showFav=false;$("#q").value="";renderChips();render()};

// ===== модалка с подробным описанием =====
let mIdx = -1;
const overlay = $("#overlay");
function mdLite(s){return esc(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>");}
function toggleFav(k){favs.has(k)?favs.delete(k):favs.add(k); saveFavs(); renderChips(); render();}
function openModal(key){
  const i = lastRows.findIndex(d=>d.name===key);
  if(i<0) return; mIdx=i; fillModal(); overlay.classList.add("show"); document.body.style.overflow="hidden";
}
function closeModal(){overlay.classList.remove("show"); mIdx=-1; document.body.style.overflow="";}
function navModal(dir){if(mIdx<0||!lastRows.length)return; mIdx=(mIdx+dir+lastRows.length)%lastRows.length; fillModal();}
function fillModal(){
  const d = lastRows[mIdx]; if(!d) return;
  $("#mcat").textContent = CATLABEL[d.cat]||d.cat;
  $("#mname").textContent = d.name;
  $("#mlong").innerHTML = d.long ? mdLite(d.long)
     : `<span class="nodesc">${esc(d.desc||"Подробное описание пока не добавлено.")}</span>`;
  const act=[];
  if(d.url){
    act.push(`<a class="btn primary" href="${esc(d.url)}" target="_blank" rel="noopener">Открыть ↗</a>`);
    act.push(`<button class="btn" id="mcopy">Копировать ссылку</button>`);
  }
  act.push(`<button class="btn" id="mfav">${favs.has(d.name)?'★ В избранном':'☆ В избранное'}</button>`);
  $("#mact").innerHTML = act.join("");
  $("#msrc").innerHTML = "Источник: " + d.sources.map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noopener">@${esc(s.author)}</a>`).join(", ");
  $("#mpos").textContent = `${mIdx+1} / ${lastRows.length}`;
  if(d.url) $("#mcopy").onclick=()=>{navigator.clipboard.writeText(d.url); $("#mcopy").textContent="Скопировано ✓";};
  $("#mfav").onclick=()=>{toggleFav(d.name); fillModal();};
}
$("#mx").onclick=closeModal;
$("#mprev").onclick=()=>navModal(-1);
$("#mnext").onclick=()=>navModal(1);
overlay.onclick=e=>{if(e.target===overlay)closeModal();};

document.addEventListener("keydown",e=>{
  if(overlay.classList.contains("show")){
    if(e.key==="Escape")closeModal();
    else if(e.key==="ArrowLeft")navModal(-1);
    else if(e.key==="ArrowRight")navModal(1);
    return;
  }
  if(e.key==="/"&&document.activeElement!==$("#q")){e.preventDefault();$("#q").focus()}
  if(e.key==="Escape"){$("#q").value="";query="";render();$("#q").blur()}
});

$("#stat").textContent = `${DATA.length} ссылок · ${CATS.length} категорий`;
$("#total").textContent = DATA.length;
renderChips(); render();
</script>
</body>
</html>"""

HTML = HTML.replace("__DATA__", DATA_JSON).replace("__CATS__", CATS_JSON)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(HTML)
print("index.html готов:", len(HTML), "байт")
