from books_scraper import BooksScraper


HTML = """
<html>
  <body>
    <article class="product_pod">
      <p class="star-rating Three"></p>
      <h3><a href="../../../a-light-in-the-attic_1000/index.html" title="A Light in the Attic">A Light...</a></h3>
      <div class="product_price">
        <p class="price_color">£51.77</p>
        <p class="instock availability">In stock</p>
      </div>
    </article>
    <li class="next"><a href="page-2.html">next</a></li>
  </body>
</html>
"""


def test_parse_catalog_page_extracts_book_fields():
    scraper = BooksScraper()
    books = scraper.parse_catalog_page(HTML, "https://books.toscrape.com/catalogue/page-1.html")

    assert len(books) == 1
    assert books[0].title == "A Light in the Attic"
    assert books[0].price_gbp == 51.77
    assert books[0].rating == 3
    assert books[0].availability == "In stock"
    assert books[0].detail_url == "https://books.toscrape.com/a-light-in-the-attic_1000/index.html"


def test_find_next_page_returns_absolute_url():
    scraper = BooksScraper()

    assert scraper.find_next_page(HTML, "https://books.toscrape.com/catalogue/page-1.html") == (
        "https://books.toscrape.com/catalogue/page-2.html"
    )


def test_parse_price_handles_mojibake_currency_symbol():
    assert BooksScraper.parse_price("Â£51.77") == 51.77
