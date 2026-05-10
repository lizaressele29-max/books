# Books to Scrape Parser

## Постановка задачи

Цель проекта - собрать каталог книг с сайта [Books to Scrape](https://books.toscrape.com/) и сохранить данные в удобном формате для дальнейшего анализа.

Такой парсер может быть основой для учебного проекта по анализу ассортимента интернет-магазина: можно сравнивать цены, распределение рейтингов, наличие книг и формировать витрину рекомендаций.

Парсер собирает:

- название книги;
- цену в фунтах;
- рейтинг от 1 до 5;
- статус наличия;
- ссылку на страницу книги.

Сайт `books.toscrape.com` выбран потому, что он создан специально для практики веб-парсинга и не содержит агрессивных антибот-механизмов.

## Структура проекта

- `books_scraper.py` - основной код парсера.
- `tests/` - unit-тесты для проверки разбора HTML.
- `requirements.txt` - зависимости.
- `examples/` - папка для примеров выходных данных.

## Установка

Требуется Python 3.

```bash
python -m pip install -r requirements.txt
```

Если используется команда `python3`:

```bash
python3 -m pip install -r requirements.txt
```

## Запуск

Сохранить все книги в Excel:

```bash
python books_scraper.py -o output/books.xlsx
```

Сохранить первые две страницы в CSV:

```bash
python books_scraper.py --max-pages 2 -o output/books.csv
```

Сохранить результат в JSON:

```bash
python books_scraper.py -o output/books.json
```

## Запуск тестов

```bash
pytest
```

## Пример результата

Пример строк выходных данных:

| Название | Цена, GBP | Рейтинг | Наличие | Ссылка |
|---|---:|---:|---|---|
| A Light in the Attic | 51.77 | 3 | In stock | https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html |
| Tipping the Velvet | 53.74 | 1 | In stock | https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html |
| Soumission | 50.10 | 1 | In stock | https://books.toscrape.com/catalogue/soumission_998/index.html |

## Как работает парсер

1. Начинает обход с `https://books.toscrape.com/catalogue/page-1.html`.
2. Загружает HTML через `requests`.
3. Разбирает страницу через `BeautifulSoup`.
4. Находит карточки книг по селектору `article.product_pod`.
5. Из каждой карточки достает название, цену, рейтинг, наличие и ссылку.
6. Находит ссылку `next` и переходит на следующую страницу.
7. Останавливается, когда следующей страницы больше нет или достигнут лимит `--max-pages`.
8. Экспортирует данные в `.xlsx`, `.csv` или `.json`.

## Возможность дальнейшей интеграции

Основная логика вынесена в класс `BooksScraper`, а экспорт - в отдельные функции. Поэтому парсер можно переиспользовать в более крупном проекте: например, добавить сбор категорий, подробных описаний книг, UPC, налогов или объединить данные с другими книжными каталогами.
