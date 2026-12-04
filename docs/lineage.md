# Документирование аналитического контура (Data Lineage)

## 1. Контекст анализа

**Вопрос:** В каких районах Нью-Йорка различаются цены и доступность жилья?

**Выбранное значение метрики:** Медианная цена за ночь для района **Манхэттен** (Manhattan). 
- **Значение:** **$265.0** (взято из таблицы `main_grouping` в ЛР № 5).
- **Единица измерения:** доллары США (USD).
- **Период и срез:** Статичный снимок данных, срез `neighbourhood_group = 'Manhattan'`.
- **Участие записей:** В расчет медианы вошло **13681** объявление (только те, у которых `price > 0`).

**Исходные данные:**
- **Первоисточник:** Inside Airbnb (публичный снимок данных).
- **Способ загрузки:** HTTP-запрос через Airflow DAG (`ingest_raw.py`).
- **Точный путь в `raw`:** `s3://raw/nyc-airbnb-listings/ingested_on=2026-11-03/listings.csv`

## 2. Схема происхождения данных (data lineage)

```mermaid
graph TD
    A[Источник: Inside Airbnb HTTP] -->|ingest_raw.py: скачивание байтов| B(Raw: listings.csv)
    B -->|fix_lab3.py: очистка, добавление флагов| C(Staging: staging.parquet)
    B -->|fix_lab3.py: отбраковка отрицательных цен| Q(Quarantine: quarantine.parquet)
    C -->|run_lab4_fix.py: копирование всех полей без агрегации| D(Mart: listings.parquet)
    D -->|run_lab5.py: SQL-агрегации и оконные функции| E(Результаты ЛР5: main_grouping, refined_grouping, individual_values)
