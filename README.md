# Blueprint Project Builder

Небольшой CLI-инструмент для «создания проекта из чертежей».

## Что делает
- Сканирует папку с чертежами (`.dwg`, `.dxf`, `.pdf`, изображения).
- Классифицирует чертежи по типам (архитектура, электрика, сантехника и т.д.) по имени файла.
- Формирует:
  - `project_manifest.json` — структурированный манифест проекта.
  - `PROJECT_SUMMARY.md` — человекочитаемую сводку.

## Запуск
```bash
python -m src.blueprint_project.cli --input ./drawings --output ./project_out --name "Проект здания"
```

## Пример
```bash
mkdir -p drawings
cp sample_data/* drawings/
python -m src.blueprint_project.cli --input drawings --output project_out --name "Жилой дом"
```
