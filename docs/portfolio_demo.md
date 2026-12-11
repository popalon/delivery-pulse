# Проверенная демонстрация DeliveryPulse

Данные полностью синтетические: seed 42, full, 50 000 заказов, 12 месяцев с 2024-01-01. Это учебный аналитический кейс без заявленного коммерческого эффекта.

[Полный прогон](https://github.com/popalon/delivery-pulse/actions/runs/46553055786), analysis commit d81f0100b62747182edc7151c3ad242a432546a2. Позднее исправлены только отображение месяцев, подпись underflow, схемы и документация; модели не пересчитывались.

- DQ: 270 проверок, 0 critical, 0 error, 3 warning. Пересечения водителей 10 901 и машин 19 456 отражают отсутствие календаря доступности в генераторе; 206 перегрузов в пределах заданного допуска. Предупреждения не замалчиваются.
- DuckDB: performance 50 000; financial 50 000; route_daily 8 610; customer_monthly 2 160; vehicle_reliability 5 778.
- Все EDA, H1–H6, evidence-gated рекомендации и pilot plans сформированы. H1 not_supported; H2/H3/H5 supported; H4/H6 inconclusive. [Числа и ограничения](hypothesis_results.md).
- PostgreSQL: публикация 5 витрин и справочников проверена; integration test выполнен.
- Metabase v0.63.22.5: свежий Compose-стек healthy, соединение с PostgreSQL и настоящий SQL count = 50 000 проверены. Старый тег v0.50 отсутствовал в registry и заменён конкретной версией. Существующие пользовательские тома не обновлялись.
- Полный pytest: 84 passed, 0 skipped, 69 upstream Pandas4Warning из Statsmodels. Wheel установлен и выполнен вне checkout; SQL доступен из установленного пакета.

## Галерея

Все шесть обзоров ниже — реальные **Python/Matplotlib** графики по выходам прогона. Это не снимки Metabase.

![01-executive-dashboard.png](assets/portfolio/01-executive-dashboard.png)

![02-delivery-performance.png](assets/portfolio/02-delivery-performance.png)

![03-profitability-analysis.png](assets/portfolio/03-profitability-analysis.png)

![04-fleet-reliability.png](assets/portfolio/04-fleet-reliability.png)

![05-data-quality.png](assets/portfolio/05-data-quality.png)

![06-hypothesis-testing.png](assets/portfolio/06-hypothesis-testing.png)

![Архитектура](assets/portfolio/architecture.png)

Воспроизведение: workflow portfolio-demo.yml (workflow_dispatch); scripts/portfolio_demo.py. Повторный запуск моделей может менять численно неустойчивый H4; статус inconclusive обязателен. Индивидуальный коэффициент не даёт CI диапазона H5. Рекомендации являются предложениями для пилотов, не доказанной экономией.


Iteration 1.3: run portfolio-demo.yml manually with workflow_dispatch after the workflow is available on the default branch. The demo recalculates from source and does not download prior artifacts. Temporary export/format workflows and marker JSON files have been removed; historical evidence is retained in the local portfolio workspace.
