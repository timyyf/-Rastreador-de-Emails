"""
Enriquecimento de emails.
Apos encontrar emails, busca mais emails do mesmo dominio.
Metodos:
  1. Busca web por "@dominio" para encontrar mais
  2. Gera padroes comuns baseados nos emails encontrados
"""

import re
import time
from urllib.parse import quote_plus

from search_engine import search_ddg, search_tavily, search_free
from scraper import _extract_emails, _fetch
from history import was_email_searched


COMMON_PREFIXES = [
    "contact", "info", "hello", "marketing", "sales",
    "office", "admin", "team", "support", "help",
    "business", "partnerships", "press", "media", "hr", "jobs",
    "comercial", "vendas", "atendimento", "suporte",
]

# dominios genericos que NAO vale a pena buscar
SKIP_DOMAINS = {
    "gmail.com", "hotmail.com", "yahoo.com", "outlook.com",
    "live.com", "aol.com", "icloud.com", "mail.com",
    "protonmail.com", "zoho.com", "yandex.com",
}

MAX_DOMAINS = 8  # limite de dominios para buscar


def extract_domains(emails: list[str]) -> list[str]:
    """Extrai dominios unicos, filtrando genericos."""
    domains = set()
    for email in emails:
        parts = email.lower().strip().split("@")
        if len(parts) == 2 and parts[1].strip() not in SKIP_DOMAINS:
            domains.add(parts[1].strip())
    return list(domains)[:MAX_DOMAINS]


def guess_emails_from_pattern(found_emails: list[str]) -> list[str]:
    """
    Gera emails candidatos baseado nos emails encontrados.
    Ex: se kenny@adson.com.my existe, gera contact@adson.com.my etc.
    """
    guessed = []
    domains = extract_domains(found_emails)

    for domain in domains:
        for prefix in COMMON_PREFIXES:
            candidate = f"{prefix}@{domain}"
            if not was_email_searched(candidate):
                guessed.append(candidate)

    return guessed


def search_more_emails(emails: list[str]) -> list[str]:
    """
    Busca mais emails do mesmo dominio na web.
    Limitado: max 8 dominios, 1 busca por motor, 1 URL por busca.
    """
    domains = extract_domains(emails)
    all_found = []

    for domain in domains:
        query = f'"@{domain}" email'

        # DuckDuckGo - 1 busca, 1 URL
        try:
            urls = search_ddg(query, 1)
            for url in urls[:1]:
                html, _ = _fetch(url, timeout=5)
                if html:
                    found = _extract_emails(html)
                    for e in found:
                        if e.endswith(domain) and not was_email_searched(e):
                            all_found.append(e)
        except:
            pass

        # Tavily - 1 busca, 1 URL
        try:
            urls = search_tavily(query, 1)
            for url in urls[:1]:
                html, _ = _fetch(url, timeout=5)
                if html:
                    found = _extract_emails(html)
                    for e in found:
                        if e.endswith(domain) and not was_email_searched(e):
                            all_found.append(e)
        except:
            pass

        time.sleep(0.1)

    # deduplicar
    seen = set()
    unique = []
    for e in all_found:
        if e.lower() not in seen:
            seen.add(e.lower())
            unique.append(e)

    return unique


def enrich_emails(found_emails: list[str], city: str = "", country: str = "") -> list[str]:
    """
    Funcao principal de enriquecimento.
    1. Busca mais emails do mesmo dominio na web
    2. Gera padroes comuns baseados nos emails encontrados
    Retorna lista de novos candidatos.
    """
    if not found_emails:
        return []

    print(f"\n  [ENRIQUECIMENTO] Analisando {len(found_emails)} emails...")

    # 1. Buscar mais emails na web (limitado)
    print("  [1/2] Buscando mais emails no dominio...")
    web_emails = search_more_emails(found_emails)
    print(f"    Encontrados: {len(web_emails)} novos via web")

    # 2. Gerar candidatos por padrao
    print("  [2/2] Gerando candidatos por padrao...")
    candidates = guess_emails_from_pattern(found_emails)
    print(f"    Candidatos: {len(candidates)}")

    # combinar
    all_new = list(web_emails)
    for c in candidates:
        if c not in all_new and not was_email_searched(c):
            all_new.append(c)

    print(f"  Total novos candidatos: {len(all_new)}")

    return all_new
