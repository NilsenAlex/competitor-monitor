# Публикация «Конкурентоскопа» на GitHub

## Что этот проект намеренно не публикует

- `.env` — в нём находится ваш ProxyAPI/OpenAI ключ.
- `data/history.json` — локальная история запросов.
- `data/screenshots/` и `data/*.pdf` — локально собранные материалы сайтов. Перед публикацией материалов конкурентов отдельно проверьте права и условия использования.
- `desktop/dist/`, `desktop/build/` — бинарная сборка и временные файлы. EXE можно пересобрать по инструкции в README.

Шаблон `.env.example` безопасен для публикации: значения ключей в нём пустые.

## 1. Подготовка локальной папки

Убедитесь, что в корне проекта обновлённый `.gitignore` и лежит `README.md`. Не удаляйте локальный `.env`: он нужен для запуска, но должен оставаться только на компьютере.

Откройте PowerShell в папке `PEm08`:

```powershell
Set-Location "$HOME\Downloads\PEm08_сдача\PEm08"
git --version
```

Если Git не установлен, установите Git for Windows или используйте GitHub Desktop.

## 2. Создание пустого репозитория

На GitHub выберите **New repository**, задайте название, например `competitor-monitor`, включите **Public** и создайте пустой репозиторий. Не выбирайте добавление README, `.gitignore` или лицензии: эти файлы уже есть в проекте.

Скопируйте HTTPS-адрес репозитория, он выглядит примерно так: `https://github.com/ВАШ_ЛОГИН/competitor-monitor.git`.

## 3. Проверка исключённых файлов и первый push

В PowerShell, находясь в папке проекта, выполните по очереди:

```powershell
git init
git branch -M main
git add .
git status --short
```

Просмотрите список. В нём **не должно быть** `.env`, `data/history.json`, файлов из `data/screenshots/`, `desktop/dist/` или `desktop/build/`. Проверить, что секреты игнорируются:

```powershell
git check-ignore -v .env data/history.json data/screenshots/buck.png desktop/dist/CompetitorMonitor.exe
```

Если `.env` уже был добавлен в Git раньше, уберите его только из индекса, оставив на диске:

```powershell
git rm --cached .env
```

После проверки создайте коммит и отправьте проект:

```powershell
git commit -m "Prepare competitor monitoring MVP"
git remote add origin https://github.com/ВАШ_ЛОГИН/competitor-monitor.git
git push -u origin main
```

Замените пример URL на адрес своего репозитория. GitHub может открыть вход в браузере.

## Важно

- Никогда не добавляйте `.env` командой `git add -f`.
- Если сомневаетесь, остановитесь до `git push` и проверьте `git status --short`.
- Не публикуйте скриншоты/изображения конкурентов без разрешения. Их можно оставить локально и показать преподавателю отдельно.
- Не помещайте API-ключ в README, Python-файлы, коммиты, скриншоты терминала или GitHub Actions.
