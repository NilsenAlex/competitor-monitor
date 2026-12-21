# Документация API

Base URL по умолчанию: `http://127.0.0.1:8000`. Все ответы — JSON, кроме веб-страницы `/`.

## `POST /analyze_text` (алиас `/analyzetext`)

JSON body:

```json
{"text":"Текст конкурентного предложения, не менее 10 символов","competitor_name":"COLLINS"}
```

Возвращает `summary`, `strengths`, `weaknesses`, `unique_offers`, `recommendations`, `design_score`, `animation_potential`, `evidence`.

## `POST /analyze_image` (алиас `/analyzeimage`)

`multipart/form-data`: `file` — JPEG/PNG/WEBP/GIF (до 10 MB), `competitor_name` — optional. Вернёт описание, визуальный стиль, инсайты, рекомендации и оценки. Файл проверяется через Pillow до передачи провайдеру.

## `POST /parse_demo` (алиас `/parsedemo`)

```json
{"url":"https://www.buck.co/","competitor_name":"Buck"}
```

Selenium открывает страницу в headless Chrome, извлекает заголовок, `h1`, первый непустой абзац и ограниченный фрагмент текста. Backend отправляет извлечённый текст на анализ и возвращает `source` с извлечёнными полями. Разрешены только публичные HTTP(S) URL. Для работы нужны Chrome/Chromium и сетевой доступ.

## `GET /history` и `DELETE /history`

GET возвращает массив `items` с временем, типом, кратким входом и JSON-результатом. Хранятся максимум 10 последних записей в `data/history.json`. DELETE очищает локальную историю.

## `GET /competitors` и `GET /health`

Возвращает seed-список пяти студий и статус backend/наличия API-ключа (сам ключ не возвращается).

## Ошибки

- `413` — изображение больше установленного лимита.
- `415` — неподдерживаемый или некорректный файл.
- `422` — неверные параметры или URL заблокирован проверкой безопасности.
- `503` — провайдер API выбран, но ключ не задан.
- `502` — ошибка AI API или обработки ответа.
