"""
Motor de busca v5.0 - Multi-fonte real.
DuckDuckGo + Tavily (gratis) + searchfree + Diretorios.
Todos funcionam SEM API key.
"""

import time
import requests
from urllib.parse import quote_plus, urlparse
from bs4 import BeautifulSoup

from config import USER_AGENT, REQUEST_TIMEOUT
from history import was_url_searched

SKIP = [
    "google.com", "google.co", "googleapis", "gstatic",
    "youtube.com", "facebook.com", "twitter.com", "x.com",
    "instagram.com", "linkedin.com", "wikipedia.org",
    "apple.com", "microsoft.com", "amazon", "reddit.com",
    "pinterest.com", "tiktok.com", "bing.com/aclick",
]

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": USER_AGENT})


def _valid(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        d = p.netloc.lower().replace("www.", "")
        if not d or "." not in d:
            return False
        return not any(s in d for s in SKIP)
    except:
        return False


def _dedup(urls):
    seen = set()
    out = []
    for u in urls:
        k = u.lower().rstrip("/")
        if k not in seen:
            seen.add(k)
            out.append(u)
    return out


# ============================================================
# 1. DUCKDUCKGO (ja funciona)
# ============================================================

def search_ddg(query, max=10):
    urls = []
    try:
        from ddgs import DDGS
        for r in DDGS().text(query, max_results=max):
            url = r.get("href", "")
            if url and _valid(url):
                urls.append(url)
    except:
        pass
    return _dedup(urls)


# ============================================================
# 2. TAVILY (gratis, sem API key - modo keyless)
# ============================================================

def search_tavily(query, max=10):
    """Tavily Search - gratuito sem API key."""
    urls = []
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            headers={
                "Content-Type": "application/json",
                "X-Tavily-Access-Mode": "keyless",
            },
            json={"query": query, "max_results": max},
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            for r in data.get("results", []):
                url = r.get("url", "")
                if url and _valid(url):
                    urls.append(url)
    except:
        pass
    return _dedup(urls)


# ============================================================
# 3. SEARCHFREE.SITE (API gratis, sem chave)
# ============================================================

def search_free(query, max=10):
    """SearchFree API - gratuito, sem registro."""
    urls = []
    try:
        resp = requests.post(
            "https://searchfree.site/api/search",
            headers={"Content-Type": "application/json"},
            json={"query": query, "max_results": max, "search_depth": "basic"},
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            for r in data.get("results", []):
                url = r.get("url", "")
                if url and _valid(url):
                    urls.append(url)
    except:
        pass
    return _dedup(urls)


# ============================================================
# 4. BRAVE SEARCH (HTML scrape)
# ============================================================

def search_brave(query, max=10):
    """Brave Search - scrape via HTML."""
    urls = []
    try:
        resp = SESSION.get(
            "https://search.brave.com/search",
            params={"q": query},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            for a in soup.select("a[href]"):
                href = a["href"]
                if href.startswith("http") and "brave.com" not in href:
                    if _valid(href):
                        urls.append(href)
    except:
        pass
    return _dedup(urls[:max])


# ============================================================
# 5. DIRETORIOS (Scrape direto)
# ============================================================

def scrape_clutch(category, city, country):
    urls = []
    q = f"{category} {city} {country}"
    try:
        resp = SESSION.get(f"https://clutch.co/search?query={quote_plus(q)}", timeout=12)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            for a in soup.find_all("a", href=True):
                h = a["href"]
                if any(x in h for x in ["/agencies/", "/company/", "/providers/"]):
                    full = h if h.startswith("http") else f"https://clutch.co{h}"
                    if _valid(full):
                        urls.append(full)
    except:
        pass
    return urls


def scrape_sortlist(category, city, country):
    urls = []
    q = f"{category} {city} {country}"
    try:
        resp = SESSION.get(f"https://sortlist.com/s/{quote_plus(q)}", timeout=12)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            for a in soup.find_all("a", href=True):
                h = a["href"]
                if any(x in h for x in ["/agency/", "/company/", "/prestation/"]):
                    full = h if h.startswith("http") else f"https://sortlist.com{h}"
                    if _valid(full):
                        urls.append(full)
    except:
        pass
    return urls


def scrape_goodtal(category, city, country):
    urls = []
    q = f"{category} {city} {country}"
    try:
        resp = SESSION.get(f"https://www.goodtal.com/search?q={quote_plus(q)}", timeout=12)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            for a in soup.find_all("a", href=True):
                h = a["href"]
                if "/company/" in h or "/agencies/" in h:
                    full = h if h.startswith("http") else f"https://www.goodtal.com{h}"
                    if _valid(full):
                        urls.append(full)
    except:
        pass
    return urls


def scrape_directories(category, city, country):
    all_urls = []
    all_urls.extend(scrape_clutch(category, city, country))
    all_urls.extend(scrape_sortlist(category, city, country))
    all_urls.extend(scrape_goodtal(category, city, country))
    return _dedup(all_urls)


# ============================================================
# FUNCAO PRINCIPAL
# ============================================================

def search_all(queries, city, country, category,
               use_ddg=True, use_tavily=True, use_free=True,
               use_brave=True, use_dirs=True,
               max_results=10):
    """Busca em todas as fontes e retorna URLs."""
    all_urls = []
    engines = []
    if use_ddg: engines.append("DuckDuckGo")
    if use_tavily: engines.append("Tavily")
    if use_free: engines.append("SearchFree")
    if use_brave: engines.append("Brave")
    if use_dirs: engines.append("Diretorios")

    print(f"  Fontes: {', '.join(engines)}")
    print()

    queries_to_run = queries[:6]
    print(f"  {len(queries_to_run)} queries...")
    print()

    for i, q in enumerate(queries_to_run):
        print(f"  [{i+1}] {q[:60]}")

        if use_ddg:
            r = search_ddg(q, max_results)
            all_urls.extend(r)
            if r: print(f"      DDG: {len(r)}")

        if use_tavily:
            r = search_tavily(q, 5)
            all_urls.extend(r)
            if r: print(f"      Tavily: {len(r)}")

        if use_free:
            r = search_free(q, 5)
            all_urls.extend(r)
            if r: print(f"      Free: {len(r)}")

        if use_brave:
            r = search_brave(q, 5)
            all_urls.extend(r)
            if r: print(f"      Brave: {len(r)}")

        time.sleep(0.1)

    # Diretorios
    if use_dirs:
        print("  [DIR] Diretorios...")
        r = scrape_directories(category, city, country)
        all_urls.extend(r)
        print(f"      {len(r)} URLs")

    # Filtrar ja visitados
    unique = _dedup(all_urls)
    from history import load_searched_urls
    searched = load_searched_urls()
    new = [u for u in unique if u.lower().rstrip("/") not in searched]

    print(f"\n  Total: {len(unique)} | Novas: {len(new)}")
    return new


def search_ddg_only(query, max=10):
    return search_ddg(query, max)

def search_google(query, max=10):
    return []

def search_google_maps(query, city, country):
    return []
