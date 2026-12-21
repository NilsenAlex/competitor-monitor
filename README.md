# Конкурентоскоп — мультимодальный AI-анализатор рынка

Учебный MVP для ниши **брендинг / графический дизайн / motion design**. Анализирует конкурентный текст и изображения, умеет открыть публичную страницу через Selenium, извлекает `title`, `h1` и первый абзац, просит AI подготовить структурированный разбор и хранит последние 10 запросов в локальном JSON-файле.

## Что реализовано

- FastAPI backend: `/analyze_text`, `/analyze_image`, `/parse_demo`, `/history`, `/health`, `/competitors`.
- Совместимые алиасы из задания: `/analyzetext`, `/analyzeimage`, `/parsedemo`.
- Структурированный JSON: сильные/слабые стороны, УТП, рекомендации, `design_score` (0–10), `animation_potential` (0–10), свидетельства из материала.
- Компактный веб-интерфейс на русском языке, доступен по адресу `http://127.0.0.1:8000/`.
- Отдельный клиент для PyQt6 с вкладками для текста, изображений, URL и истории.
- Демо-список пяти публичных дизайн- и motion-студий в `data/competitors.json`.
- Секреты читаются из `.env`, исключены из Git через `.gitignore`.

## Быстрый запуск в Windows PowerShell

Извлеките архив, откройте PowerShell в папке `PEm08` и выполните:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

В `.env` укажите **один** провайдер. Для OpenAI API:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=ваш_ключ_из_OpenAI_API_Platform
OPENAI_MODEL=gpt-4o-mini
```

Это отдельный ключ OpenAI API, не пароль и не подписка ChatGPT. Не отправляйте ключ в чат и не добавляйте `.env` в Git. Чтобы использовать ProxyAPI, задайте `AI_PROVIDER=proxyapi`, `PROXY_API_KEY` и совместимый `AI_BASE_URL` из актуальной документации ProxyAPI; если у них другое имя модели — задайте `AI_MODEL`.

Запуск backend:

```powershell
uvicorn run:app --reload
```

Откройте `http://127.0.0.1:8000/`. Swagger-документация: `http://127.0.0.1:8000/docs`. Для автоматического парсинга URL установите Google Chrome или Chromium. Selenium Manager при первом запуске может загрузить подходящий driver.

### Проверка API

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod -Method Post http://127.0.0.1:8000/analyze_text `
  -ContentType 'application/json' `
  -Body '{"text":"Студия создаёт яркие анимационные ролики для брендов за 2 недели.","competitor_name":"Demo Studio"}'
```

Для изображения используйте multipart endpoint `/analyze_image`; Swagger UI на `/docs` позволяет загрузить файл. Для сайта отправьте `{"url":"https://www.pentagram.com/","competitor_name":"Pentagram"}` в `/parse_demo`.

## Desktop-приложение и EXE (Windows)

Backend должен работать отдельно. Во втором PowerShell окне:

```powershell
cd desktop
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Сборка `.exe`:

```powershell
python build.py
```

EXE появится в `desktop/dist/CompetitorMonitor.exe`. Это клиент, он подключается к backend по `http://127.0.0.1:8000`; backend и секреты в EXE не встраиваются. Собирать и запускать Windows EXE следует на Windows.

## Состав проекта

```text
PEm08/
├── app/
│   ├── main.py                 # FastAPI endpoints
│   ├── models.py               # Pydantic request/response схемы
│   ├── config.py               # Настройки через env
│   ├── services/
│   │   ├── ai_service.py       # OpenAI / ProxyAPI, JSON и vision
│   │   ├── parsing_service.py  # Selenium, извлечение данных сайта
│   │   └── history_service.py  # Последние 10 запросов
│   └── static/index.html       # Веб-интерфейс
├── data/competitors.json       # 5 демо-конкурентов
├── desktop/                    # PyQt6 GUI и build.py
├── tests/                      # Проверки API
├── .env.example                # Шаблон настроек, без секретов
├── .gitignore
├── docs.md
├── requirements.txt
└── run.py
```

## Автоматические проверки

```powershell
python -m pip install pytest
pytest -q
```

## Публикация

Для GitHub публикуйте папку проекта без `.env`, `data/history.json`, пользовательских PDF/скриншотов и собранных бинарников. Перед публикацией проверьте `git status` и содержимое `.gitignore`. Уважайте авторские права и условия сайтов при сохранении конкурентных материалов. Подробная пошаговая инструкция — в [`GITHUB_ПУБЛИКАЦИЯ.md`](GITHUB_ПУБЛИКАЦИЯ.md).

### Снимки сайтов для папки `data/`

После установки backend-зависимостей и Chrome/Chromium можно собрать актуальные снимки первых страниц пяти демонстрационных конкурентов:

```powershell
python scripts/capture_competitors.py
```

Скрипт сохранит PNG в `data/screenshots/`. Снимки — только локальные учебные материалы; соблюдайте условия сайтов и не загружайте их в публичный GitHub без права публикации.
