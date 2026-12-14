# Служебные скрипты

| Скрипт | Назначение |
|---|---|
| `process_assets.py` | Подготовка изображений из папки задания: уменьшение, JPEG/WebP, удаление фона логотипа и клипарта ABC, аккуратные кадры |
| `make_diagrams.py` | Генерация `docs/diagrams/use-case.svg` и `docs/diagrams/class-diagram.svg` |
| `render.mjs` | Съёмка скриншотов через headless Microsoft Edge (CDP): viewport/full-page, мобильная эмуляция, действия перед кадром |
| `check_links.py` | Проверка внутренних ссылок, якорей, изображений и дублей `id` в HTML |
| `build_report.py` | Сборка `docs/report/Пояснительная_записка.docx` из текста и подготовленных изображений |

## Примеры

```powershell
# обработать исходные изображения (путь к папке задания)
python tools/process_assets.py "C:\путь\к\папке\с\исходниками"

# пересобрать SVG-диаграммы, затем PNG — рендером SVG в Edge
python tools/make_diagrams.py

# проверить ссылки
python tools/check_links.py

# пересобрать отчёт DOCX
python tools/build_report.py
```

`render.mjs` рассчитан на запуск вне файловой песочницы, если headless-браузеру запрещено создавать свои процессы:

```powershell
node tools/render.mjs --url http://127.0.0.1:3000/ --out docs/screenshots/page.png --width 1440 --height 1000 --full
```

Для пакетной съёмки используется JSON-массив записей вида:

```json
[
  {
    "url": "http://127.0.0.1:3000/",
    "out": "docs/screenshots/page.png",
    "width": 1440,
    "height": 1000,
    "full": false
  }
]
```

Поддерживаются поля `mobile`, `dpr`, `expr` (вернуть значение и не делать снимок), `action` (выполнить JS перед снимком), `scrollTo` (селектор для прокрутки) и `waitAfterAction`.

PNG-версии диаграмм в отчёте получены рендерингом SVG в Edge при `--window-size`, совпадающем с размером SVG.
