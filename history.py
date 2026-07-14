"""
Sistema de historico e memoria.
Evita buscar emails e URLs ja processados.
"""

import os
from datetime import datetime

from config import HISTORY_DIR, HISTORY_FILE, HISTORY_URLS_FILE, HISTORY_EMAILS_SIMPLE


def _ensure_dir():
    os.makedirs(HISTORY_DIR, exist_ok=True)


def load_searched_emails() -> set:
    """Carrega emails ja encontrados."""
    _ensure_dir()
    emails = set()
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    email = line.split("|")[0].strip().lower()
                    emails.add(email)
    return emails


def _update_simple_file():
    """Atualiza arquivo simples com apenas emails (um por linha) para copiar."""
    if not os.path.exists(HISTORY_FILE):
        return
    emails = []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                email = line.split("|")[0].strip()
                if email:
                    emails.append(email)
    # remover duplicatas mantendo ordem
    seen = set()
    unique = []
    for e in emails:
        if e.lower() not in seen:
            seen.add(e.lower())
            unique.append(e)
    with open(HISTORY_EMAILS_SIMPLE, "w", encoding="utf-8") as f:
        for e in unique:
            f.write(e + "\n")


def save_email(email: str, company: str = "", source: str = ""):
    """Salva um email encontrado no historico."""
    _ensure_dir()
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        entry = email.lower()
        if company:
            entry += f" | {company}"
        if source:
            entry += f" | {source}"
        entry += f" | {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        f.write(entry + "\n")
    _update_simple_file()


def save_emails_batch(emails: list[dict]):
    """Salva varios emails de uma vez."""
    _ensure_dir()
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        for item in emails:
            email = item.get("email", "").lower()
            company = item.get("company_name", "")
            source = item.get("source", "")
            entry = email
            if company:
                entry += f" | {company}"
            if source:
                entry += f" | {source}"
            entry += f" | {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            f.write(entry + "\n")
    _update_simple_file()


def load_searched_urls() -> set:
    """Carrega URLs ja visitadas."""
    _ensure_dir()
    urls = set()
    if os.path.exists(HISTORY_URLS_FILE):
        with open(HISTORY_URLS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.add(line.lower())
    return urls


def save_url(url: str):
    """Salva uma URL visitada."""
    _ensure_dir()
    with open(HISTORY_URLS_FILE, "a", encoding="utf-8") as f:
        f.write(url.lower() + "\n")


def save_urls_batch(urls: list[str]):
    """Salva varias URLs de uma vez."""
    _ensure_dir()
    with open(HISTORY_URLS_FILE, "a", encoding="utf-8") as f:
        for url in urls:
            f.write(url.lower() + "\n")


def get_history_stats() -> dict:
    """Retorna estatisticas do historico."""
    emails = load_searched_emails()
    urls = load_searched_urls()
    return {
        "total_emails": len(emails),
        "total_urls": len(urls),
    }


def was_email_searched(email: str) -> bool:
    """Verifica se um email ja foi pesquisado."""
    return email.lower() in load_searched_emails()


def was_url_searched(url: str) -> bool:
    """Verifica se uma URL ja foi visitada."""
    return url.lower() in load_searched_urls()


def clear_history():
    """Limpa todo o historico."""
    _ensure_dir()
    for f in [HISTORY_FILE, HISTORY_URLS_FILE, HISTORY_EMAILS_SIMPLE]:
        if os.path.exists(f):
            os.remove(f)
