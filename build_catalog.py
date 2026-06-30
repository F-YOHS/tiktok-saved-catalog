#!/usr/bin/env python3
"""Собирает catalog.json из work/*/meta.json + transcript.txt + извлечённой сути (ENRICH)."""
import json, glob, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))

# Вычлененная вручную суть (то, что Claude прочитал со слайдов/кадров)
ENRICH = {
 "bitlabs0__7629268367999765782": {"тема":"обучение","суть":"Бесплатный сайт для начинающих программистов: теория + практика, много языков, без платных курсов","проекты":[]},
 "german.bragin__7633627665215376648": {"тема":"AI/разработка","суть":"Разбор: что такое программирование с нейросетями и LLM (видео без аудиодорожки)","проекты":[]},
 "iirepresent__7628908467197152533": {"тема":"сайты","суть":"Сайт-роадмап обучения навыкам (напр. геймдев): пошаговый план тем + источники для освоения скила","проекты":["roadmap.sh (вероятно)"]},
 "iirepresent__7647521209734778133": {"тема":"сайты","суть":"Сайт для изучения любой темы/учебника: загружаешь PDF или тему → готовая презентация с понятными объяснениями и визуализациями. Ссылка в его телеге","проекты":[]},
 "ilyamaslennikov__7649022969431297287": {"тема":"AI/Claude","суть":"Claude Code превращается в Motion Studio через скилл Remotion: ставится одной командой, описываешь что хочешь → промо-видео, моушн-графика, анимации без таймлайнов","проекты":["Remotion (скилл для Claude Code)"]},
 "lesha_cto__7654115234310786322": {"тема":"VPN/обход блокировок","суть":"Как работает VPN-протокол Hysteria 2: на базе QUIC, быстрый, у DPI РКН нет сигнатур рукопожатий как у WireGuard/OpenVPN","проекты":["Hysteria 2"]},
 "mastertrapaholic__7646215806480567568": {"тема":"github-подборка","суть":"Бесплатные GitHub-проекты","проекты":["Cobalt (скачивание медиа)","Screenity (запись экрана в браузере)","Squoosh (сжатие изображений)"]},
 "mastertrapaholic__7647178687212735760": {"тема":"github-подборка","суть":"Недооценённые проекты","проекты":["Microsoft PowerToys","Upscayl (апскейл изображений)"]},
 "shpkariin__7626507609809358103": {"тема":"сайты","суть":"devdocs.io — вся документация всех языков и популярных фреймворков в одном месте","проекты":["devdocs.io"]},
 "simplify_ai__7624929591060073750": {"тема":"сайты","суть":"«Сайты ч.207»: генерация 3D-моделей по текстовому промпту, скачать в удобном формате","проекты":[]},
 "simplify_ai__7643519220369624342": {"тема":"сайты","суть":"«ч.241»: библиотека анимированных UI-блоков (таймеры, текст, кнопки, переходы, эффект за курсором), копируешь код","проекты":[]},
 "simplify_ai__7644304110921010465": {"тема":"сайты","суть":"«ч.243»: 3D-визуализация как работают сложные вещи (самолёты, машины, тело человека)","проекты":[]},
 "viralex_ai__7649121510791056647": {"тема":"AI/Claude","суть":"Claude подстраивается под формулировку вопроса (соглашается и так, и наоборот) — объективно не оценивает. Решение: скилл claude-consul","проекты":["claude-consul (скилл)"]},

 "github_radar__7634509754131434759": {"тема":"github-подборка: проекты недели","суть":"Самые популярные репозитории недели","проекты":["Alishahtyari/free-claude-code","huggingface/ml-intern","ZAnzu/hackingtool","Fincept-Corporation/FinceptTerminal","CJackHwang/ds2api","AIDC-AI/Pixelle-Video","trycua/cua","HKUDS/DeepTutor","siddharthvadern/openscreen","google-ai-edge/LiteRT-LM"]},
 "github_radar__7635243557078666503": {"тема":"github-подборка: Windows","суть":"Опенсорс для Windows","проекты":["massgravel/Microsoft-Activation-Scripts","ChrisTitusTech/winutil","AutoHotkey/AutoHotkey","Open-Shell/Open-Shell-Menu","ramensoftware/windhawk","fxsound/fxsound-app","sabrogden/Ditto","ntdevlabs/tiny11builder","super-productivity/super-productivity","Flow-Launcher/Flow.Launcher"]},
 "github_radar__7635649101731777799": {"тема":"github-подборка: Linux","суть":"Опенсорс для Linux","проекты":["ohmyzsh/ohmyzsh","neovim/neovim","tmux/tmux","bottlesdevs/Bottles","elkowar/eww","HyDE-Project/HyDE","brndnmtthws/conky","linuxmint/timeshift","Almamu/linux-wallpaperengine","pwr-Solaar/Solaar"]},
 "github_radar__7636000849764044050": {"тема":"github-подборка: опенсорс","суть":"Полезный опенсорс","проекты":["ajayyy/SponsorBlock","arkenfox/user.js","brave/brave-browser","spicetify/cli","ossdocumentscanner/OSS-DocumentScanner","SteamClientHomebrew/Millennium","Vendicated/Vencord","vial-kb/vial-gui","cmus/cmus","sxyazi/yazi"]},
 "github_radar__7636132009483521287": {"тема":"github-подборка: опенсорс","суть":"Опенсорс-проекты","проекты":["imputnet/helium","BetterDiscord/BetterDiscord","nekename/OpenDeck","wozniakpawel/PairPods","webadderallorg/Recordly","browser-use/browser-harness","tonhowt/omniget","rzru/nightingale","shiyu-coder/Kronos","SigNoz/signoz"]},
 "github_radar__7640064455325338887": {"тема":"github-подборка: опенсорс","суть":"Полезный опенсорс","проекты":["OISF/suricata","istio/istio","DevToys-app/DevToys","cheahjs/free-llm-api-resources","h4ck3r0day/obscura","DefGuard/defguard","keveri1024/015 (send)","smol-machines/smolvm","stablyai/orca","processone/ejabberd"]},
 "github_radar__7640257800769391890": {"тема":"github-подборка: self-hosted","суть":"Self-hosted сервисы","проекты":["mastodon/mastodon","TryGhost/Ghost","pocketbase/pocketbase","photoprism/photoprism","monicahq/monica","janeczku/calibre-web","navidrome/navidrome","FreshRSS/FreshRSS","netdata/netdata","traefik/traefik"]},
 "github_radar__7647120060162559240": {"тема":"github-подборка: self-hosted","суть":"Находки, которые нельзя пропустить (в основном self-hosted)","проекты":["usememos/memos","jellyfin/jellyfin","Stirling-Tools/Stirling-PDF","louislam/uptime-kuma","nextcloud/server","CorentinTh/it-tools","plausible/analytics","mermaid-js/mermaid","formbricks/formbricks","home-assistant/core"]},
 "github_radar__7648616025449188616": {"тема":"github-подборка: AI/мощные","суть":"10 мощных GitHub-проектов","проекты":["tauricresearch/tradingagents","heygen-ai/hyperframes","Fincept-Corporation/FinceptTerminal","harry0703/MoneyPrinterTurbo","cloudflare/agentic-inbox","OpenBMB/VoxCPM","reconure/flowsint","addyosmani/agent-skills","nangohq/nango","mem0ai/mem0"]},
 "github_radar__7648957464389405960": {"тема":"github-подборка: AI trending","суть":"10 самых популярных AI-репозиториев недели","проекты":["choprateja/headroom","microsoft/markitdown","supermemoryai/supermemory","affaan-m/ECC","Leonxlnx/taste-skill","NousResearch/hermes (agent/webui)","mvanhorn/last30days-skill","EveryInc/compound-engineering-plugin","pbakaus/impeccable"]},
 "github_radar__7649110317846334727": {"тема":"github-подборка: полезное","суть":"Полезные проекты, которые стоит сохранить","проекты":["rustdesk/rustdesk","koala73/worldmonitor","LizardByte/Sunshine","nextcloud/server","deepjyoti30/ytmdl","ventoy/Ventoy","peazip/PeaZip","bleachbit/bleachbit","RsyncProject/rsync","agalwood/Motrix"]},

 "anime.prodd__7646860818608311560": {"тема":"github-подборка: must-know","суть":"Секретные GitHub-репозитории (openpulse)","проекты":["public-apis/public-apis","sindresorhus/awesome","Chalarangelo/30-seconds-of-code","jlevy/the-art-of-command-line","EbookFoundation/free-programming-books"]},
 "anime.prodd__7647534083278376200": {"тема":"github-подборка: security/хакинг","суть":"Самые «опасные» инструменты с GitHub (pentest/OSINT)","проекты":["Flipper-XFW/Xtreme-Firmware","sherlock-project/sherlock","hash3liZer/evilginx2","peass-ng/PEASS-ng","laramies/theHarvester"]},
 "anime.prodd__7647876163888499975": {"тема":"github-подборка: AI-агенты","суть":"Open source AI-инструменты будущего","проекты":["langflow-ai/langflow","langgenius/dify","microsoft/autogen","google-gemini/gemini-cli","browser-use/browser-use","All-Hands-AI/OpenHands"]},
 "anime.prodd__7648205757913091346": {"тема":"github-подборка: self-hosted","суть":"Open source для цифровой независимости","проекты":["immich-app/immich","home-assistant/core","dani-garcia/vaultwarden","paperless-ngx/paperless-ngx","jellyfin/jellyfin","nextcloud/server"]},
 "anime.prodd__7648629314098973970": {"тема":"github-подборка: стартапы","суть":"Подборка репозиториев (опенсорс-стартапы)","проекты":["supabase/supabase","AppFlowy-IO/AppFlowy","calcom/cal.com","twentyhq/twenty","langfuse/langfuse","coollabsio/coolify"]},

 "mike.mozg__7647877600227937556": {"тема":"github-подборка: AI","суть":"8 AI-репозиториев, которые стоит забрать","проекты":["byoungd/English-level-up-tips","p-e-w/heretic","twentyhq/twenty (CRM)","mukul975/anthropic-cybersecurity-skills","affaan-m/ECC","hardikpandya/stop-slop","uin1104/understand-anything","harry0703/MoneyPrinterTurbo"]},
 "jinuuw___7643912151966534933": {"тема":"PC-приложения","суть":"PC apps, без которых не могу жить","проекты":["File Pilot (файловый менеджер)","Lossless Cut (быстрая нарезка видео)","Flow Launcher (Spotlight для Windows)","Helium (браузер с адблоком)","LocalSend (AirDrop для Windows↔phone)","Windhawk (моддинг Windows)"]},
 "oceanemin__7648153215460068626": {"тема":"сайты: must-see","суть":"10 сайтов, о которых нельзя знать","проекты":["GeoSpy (geospy.ai) — место по фото","Shodan (shodan.io) — поисковик устройств в сети","FlightRadar24 — самолёты онлайн","MarineTraffic — корабли онлайн","Library of Babel — все возможные тексты","Earth Nullschool — карта ветров/погоды","ThisPersonDoesNotExist — фейковые лица","NUKEMAP/Nuclear Secrecy — модель ядерного взрыва","Zoom Earth — спутник в реальном времени","CreepJS — цифровой отпечаток браузера"]},
 "omelnickiy_ai__7638634909032058120": {"тема":"AI/Claude скиллы","суть":"5 навыков (skills) Claude, которые стоит поставить первыми","проекты":["Grill-Me (интервьюирует тебя 10-15 вопросов)","Humanizer (убирает AI-тон)","Fact-Checker (проверяет факты)","MCP-Builder (создаёт MCP-серверы)","Prompt-Master (реструктурирует промпты)"]},
}

cat = []
for d in sorted(glob.glob(os.path.join(ROOT, "work", "*", ""))):
    name = os.path.basename(d.rstrip("/"))
    meta = {}
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp):
        try: meta = json.load(open(mp))
        except Exception: meta = {}
    tr = ""
    tp = os.path.join(d, "transcript.txt")
    if os.path.exists(tp):
        tr = open(tp, encoding="utf-8", errors="ignore").read().strip()
    en = ENRICH.get(name, {})
    cat.append({
        "id": name,
        "author": meta.get("author") or meta.get("uploader") or name.split("__")[0],
        "type": meta.get("type", "video"),
        "url": meta.get("url") or meta.get("webpage_url", ""),
        "title": (meta.get("title") or meta.get("description") or "").strip(),
        "music": meta.get("music"),
        "тема": en.get("тема", ""),
        "суть": en.get("суть", ""),
        "проекты": en.get("проекты", []),
        "transcript": tr if tr and tr not in ("(no audio track)",) else "",
    })

json.dump(cat, open(os.path.join(ROOT, "catalog.json"), "w"),
          ensure_ascii=False, indent=2)
print(f"catalog.json: {len(cat)} роликов")
print("видео:", sum(1 for c in cat if c['type']=='video'), " photo:", sum(1 for c in cat if c['type']=='photo'))
print("всего вычленено проектов/сайтов:", sum(len(c['проекты']) for c in cat))
