"""Optional helper for manually importing public college web pages into text files.
Review scraped content before treating it as official knowledge."""
import requests
from bs4 import BeautifulSoup

def fetch_page_text(url, timeout=15):
    response = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())
