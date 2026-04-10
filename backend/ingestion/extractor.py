"""Fetch and clean text from public web pages."""
import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; research/1.0)",
}

def fetch_text(url: str, max_chars: int = 8000) -> str:
    """Fetch URL and return cleaned body text, truncated to max_chars."""
    with httpx.Client(headers=HEADERS, timeout=15, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove nav, footer, ads, scripts
    for tag in soup(["nav", "footer", "script", "style", "aside", "header", "form"]):
        tag.decompose()

    # Prefer article/main content if available
    main = (
        soup.find("article")
        or soup.find("main")
        or soup.find("div", class_=lambda c: c and any(x in c for x in ["content", "post", "entry", "article"]))
    )
    target = main if main else soup

    text = " ".join(target.get_text(separator=" ").split())
    return text[:max_chars]
