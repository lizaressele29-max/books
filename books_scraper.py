import argparse
import csv
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font


BASE_URL = "https://books.toscrape.com/"
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

PRICE_PATTERN = re.compile(r"\d+(?:\.\d+)?")
EXPORT_HEADERS = [
    ("title", "Название"),
    ("price_gbp", "Цена, GBP"),
    ("rating", "Рейтинг"),
    ("availability", "Наличие"),
    ("detail_url", "Ссылка"),
]


@dataclass
class Book:
    title: str
    price_gbp: float
    rating: int
    availability: str
    detail_url: str


class BooksScraper:
    """Parser for the educational Books to Scrape catalogue."""

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                )
            }
        )

    def fetch_html(self, url: str) -> str:
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text

    @staticmethod
    def parse_price(price_text: str) -> float:
        match = PRICE_PATTERN.search(price_text)
        if match is None:
            raise ValueError(f"Could not parse price from: {price_text}")
        return float(match.group())

    def parse_catalog_page(self, html: str, page_url: str) -> List[Book]:
        soup = BeautifulSoup(html, "html.parser")
        books = []

        for item in soup.select("article.product_pod"):
            title_link = item.select_one("h3 a")
            price = item.select_one(".price_color")
            availability = item.select_one(".availability")
            rating = item.select_one("p.star-rating")

            if title_link is None or price is None or availability is None or rating is None:
                continue

            rating_word = next((cls for cls in rating.get("class", []) if cls in RATING_MAP), None)
            if rating_word is None:
                continue

            books.append(
                Book(
                    title=title_link.get("title", title_link.get_text(strip=True)),
                    price_gbp=self.parse_price(price.get_text(strip=True)),
                    rating=RATING_MAP[rating_word],
                    availability=" ".join(availability.get_text(" ", strip=True).split()),
                    detail_url=urljoin(page_url, title_link.get("href")),
                )
            )

        return books

    def find_next_page(self, html: str, page_url: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        next_link = soup.select_one("li.next a")
        if next_link is None:
            return None
        return urljoin(page_url, next_link.get("href"))

    def collect_books(self, max_pages: Optional[int] = None) -> List[Book]:
        page_url = urljoin(self.base_url, "catalogue/page-1.html")
        page_number = 1
        books = []

        while page_url:
            if max_pages is not None and page_number > max_pages:
                break

            html = self.fetch_html(page_url)
            books.extend(self.parse_catalog_page(html, page_url))
            page_url = self.find_next_page(html, page_url)
            page_number += 1

        return books


def save_to_csv(books: Iterable[Book], output_path: str) -> None:
    rows = [asdict(book) for book in books]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=[header for _, header in EXPORT_HEADERS])
        writer.writeheader()
        for row in rows:
            writer.writerow({header: row[key] for key, header in EXPORT_HEADERS})


def save_to_json(books: Iterable[Book], output_path: str) -> None:
    rows = [{header: asdict(book)[key] for key, header in EXPORT_HEADERS} for book in books]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(rows, file, ensure_ascii=False, indent=2)


def save_to_excel(books: Iterable[Book], output_path: str) -> None:
    rows = [asdict(book) for book in books]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "books"
    headers = [header for _, header in EXPORT_HEADERS]
    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for row in rows:
        sheet.append([row[key] for key, _ in EXPORT_HEADERS])

    for column_cells in sheet.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        sheet.column_dimensions[column_cells[0].column_letter].width = min(max(max_length + 2, 12), 60)

    workbook.save(output_path)


def export_books(books: List[Book], output_path: str) -> None:
    suffix = Path(output_path).suffix.lower()
    if suffix == ".csv":
        save_to_csv(books, output_path)
    elif suffix == ".json":
        save_to_json(books, output_path)
    elif suffix == ".xlsx":
        save_to_excel(books, output_path)
    else:
        raise ValueError("Unsupported output format. Use .csv, .json or .xlsx")


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse book catalogue from books.toscrape.com")
    parser.add_argument("-o", "--output", default="output/books.xlsx", help="Output file: .csv, .json or .xlsx")
    parser.add_argument("--max-pages", type=int, default=None, help="Limit pages for a quick test run")
    args = parser.parse_args()

    scraper = BooksScraper()
    books = scraper.collect_books(max_pages=args.max_pages)
    export_books(books, args.output)
    print(f"Saved {len(books)} books to {args.output}")


if __name__ == "__main__":
    main()
