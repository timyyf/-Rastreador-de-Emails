"""
Scraper v4.0 - Rapido e Simples.
Visita sites e extrai emails.
"""

import re
import time
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

from config import USER_AGENT, REQUEST_TIMEOUT, GENERIC_PREFIXES, TRUSTED_PREFIXES
from history import was_url_searched, save_url, was_email_searched

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", re.IGNORECASE)
NOISE_RE = re.compile(r"\.(png|jpg|gif|svg|css|js|webp|ico|pdf|zip|mp4)$|example\.com|test\.com|sentry\.io|wixpress|schema\.org|w3\.org|jquery|cloudflare|akamai|fontawesome|googleapis|gstatic|gravatar|acme\.com|email\.com", re.IGNORECASE)
DIR_DOMAINS = ["designrush.com", "sortlist.com", "clutch.co", "themanifest.com", "goodtal.com", "agencyspotter.com", "upcity.com"]

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,pt-BR;q=0.8",
})

CONTACT_PATHS = ["/contact", "/contacto", "/contato", "/contact-us", "/about", "/about-us"]


def _fetch(url, timeout=10):
    """Baixa pagina rapidamente."""
    try:
        resp = SESSION.get(url, timeout=timeout, allow_redirects=True)
        if resp.status_code == 200:
            ct = resp.headers.get("Content-Type", "")
            if "text/html" in ct or "application/xhtml" in ct:
                return resp.text, resp.url
    except:
        pass
    return None, None


def _extract_emails(text):
    """Extrai emails validos do texto."""
    raw = EMAIL_RE.findall(text)
    out = []
    seen = set()
    for email in raw:
        email = email.lower().strip().rstrip(".")
        if email in seen:
            continue
        if NOISE_RE.search(email):
            continue
        parts = email.split("@")
        if len(parts) != 2:
            continue
        local, domain = parts
        if len(local) < 2 or len(local) > 64:
            continue
        if any(x in domain for x in ["example", "test", "localhost"]):
            continue
        if re.match(r"^[a-f0-9]{16,}$", local):
            continue
        if "\\u" in email or "u003e" in email:
            continue
        seen.add(email)
        out.append(email)
    return out


def _company_name(soup, url):
    """Extrai nome da empresa."""
    meta = soup.find("meta", property="og:site_name")
    if meta and meta.get("content"):
        return meta["content"].strip()
    title = soup.find("title")
    if title:
        t = title.get_text(strip=True)
        for sep in [" | ", " - ", " :: ", " — "]:
            if sep in t:
                t = t.split(sep)[0].strip()
        if 2 < len(t) < 60:
            return t
    h1 = soup.find("h1")
    if h1:
        t = h1.get_text(strip=True)
        if 2 < len(t) < 80:
            return t
    return urlparse(url).netloc.replace("www.", "")


def _phone(soup, text):
    """Extrai telefone."""
    tel = soup.find("a", href=re.compile(r"^tel:"))
    if tel:
        return tel["href"].replace("tel:", "").strip()
    m = re.search(r"\+?\d[\d\s\-\(\)]{7,15}", text)
    if m:
        return m.group().strip()
    return None


def _social(soup):
    """Extrai redes sociais."""
    social = {}
    pats = {
        "linkedin": r"linkedin\.com/(company|in)/",
        "instagram": r"instagram\.com/",
        "facebook": r"facebook\.com/",
        "twitter": r"(twitter|x)\.com/",
        "youtube": r"youtube\.com/",
    }
    for a in soup.find_all("a", href=True):
        for name, pat in pats.items():
            if re.search(pat, a["href"], re.IGNORECASE):
                if name not in social:
                    social[name] = a["href"]
    return social


def _score(email, site_domain, source):
    """Pontua confianca do email."""
    conf = 70 if source == "Site Oficial" else 50
    email_domain = email.split("@")[1]
    if email_domain == site_domain:
        conf = 95
    elif site_domain in email_domain:
        conf = 85
    local = email.split("@")[0]
    if local in TRUSTED_PREFIXES:
        conf = min(conf + 5, 99)
    elif local in GENERIC_PREFIXES:
        conf = max(conf - 10, 30)
    return conf


def scrape(url, country="", city=""):
    """Scrape simplificado e rapido. Retorna lista de contatos."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    if was_url_searched(url):
        return []

    html, final = _fetch(url, timeout=8)
    if not html:
        save_url(url.lower())
        return []

    try:
        soup = BeautifulSoup(html, "lxml")
    except:
        soup = BeautifulSoup(html, "html.parser")

    text = soup.get_text(" ", strip=True)
    name = _company_name(soup, final)
    emails = _extract_emails(html + " " + text)
    phone = _phone(soup, text)
    social = _social(soup)
    domain = urlparse(final).netloc.replace("www.", "")

    # buscar paginas de contato se nao achou email
    if not emails:
        for path in CONTACT_PATHS[:2]:
            curl = urljoin(final, path)
            if was_url_searched(curl):
                continue
            ch, _ = _fetch(curl, timeout=6)
            if ch:
                csoup = BeautifulSoup(ch, "lxml") if ch else None
                if csoup:
                    emails.extend(_extract_emails(ch + " " + csoup.get_text(" ", strip=True)))
            save_url(curl.lower())
            if emails:
                break
            time.sleep(0.2)

    # buscar mailto links
    if not emails:
        for a in soup.find_all("a", href=True):
            if a["href"].startswith("mailto:"):
                e = a["href"].replace("mailto:", "").split("?")[0].strip()
                if e and e not in emails:
                    emails.append(e)

    save_url(url.lower())

    # nao retornar emails de diretorios (clutch, sortlist, etc)
    site_domain = domain.lower().replace("www.", "")
    if any(d in site_domain for d in DIR_DOMAINS):
        return []

    contacts = []
    for email in emails:
        if was_email_searched(email):
            continue
        conf = _score(email, domain, "Site Oficial")
        contacts.append({
            "company_name": name,
            "website": final,
            "email": email,
            "phone": phone or "",
            "address": "",
            "social_media": social,
            "source": "Site Oficial",
            "confidence": conf,
        })

    return contacts
