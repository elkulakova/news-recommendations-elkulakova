"""scraputils module: scraping news and moving to the next pages"""

# type: ignore[import-untyped]
import requests  # type: ignore
from bs4 import BeautifulSoup


def extract_news(parser):
    """Extract news from a given web page"""
    news_list = []
    for article in parser.find_all("article", class_="tm-articles-list__item"):
        if article.find("div", class_="tm-article-snippet tm-article-snippet"):
            author_elem = article.find(
                "a", class_="tm-user-info__username"
            )  # article.select_one('a.tm-user-info__username')
            complexity_elem = article.find(
                "span", class_="tm-article-complexity__label"
            )  # article.selecr_one('span.tm-article-complexity__label')
            title_elem = article.find("h2").find("a").find("span")  # article.select_one('h2 a span')

            news_list.append(
                {
                    "author": author_elem.get_text(strip=True) if author_elem else "-",
                    "complexity": complexity_elem.get_text(strip=True) if complexity_elem else "-",
                    "id": article.get("id"),
                    "url": "https://habr.com"
                    + article.find("h2").find("a").get("href"),  # article.select_one('h2 a')['href']
                    "title": title_elem.get_text(strip=True),  # вот тут как будто заголовок будет всегда
                }
            )

    return news_list


def extract_next_page(parser):
    """Extract next page URL"""
    page = int(parser.find("span", class_="tm-pagination__page tm-pagination__page_current").text)
    if page > 49:
        return None
    pages_av = parser.find_all("a", class_="tm-pagination__page")
    nums = [p.text for p in pages_av]
    needed_page = "".join([pages_av[n].get("href") for n, el in enumerate(nums) if int(el) == page + 1])
    return needed_page


def get_news(url, n_pages=1):
    """Collect news from a given web page"""
    news = []
    while n_pages:
        print(f"Collecting data from page: {url}")
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        news_list = extract_news(soup)
        next_page = extract_next_page(soup)
        url = f"https://habr.com{next_page}"
        news.extend(news_list)
        n_pages -= 1
    return news
