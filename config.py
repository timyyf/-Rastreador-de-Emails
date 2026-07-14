"""
Configuracao global do Global Marketing Agency Finder AI
Versao 2.0 - Multi-ferramenta
"""

import os

# === Rede ===
REQUEST_TIMEOUT = 20
MAX_RETRIES = 3
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

# === Pesquisa ===
MAX_RESULTS_PER_QUERY = 15
MAX_PAGES_TO_SCRAPE = 50
SEARCH_DELAY = 1.5
SCRAPE_DELAY = 1.0

# === History ===
HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history")
HISTORY_FILE = os.path.join(HISTORY_DIR, "emails-empresas.txt")
HISTORY_URLS_FILE = os.path.join(HISTORY_DIR, "urls-buscadas.txt")
HISTORY_EMAILS_SIMPLE = os.path.join(HISTORY_DIR, "emails.txt")  # copiar/colar

# === Emails ===
GENERIC_PREFIXES = [
    "noreply", "no-reply", "mailer-daemon", "postmaster",
    "webmaster", "abuse", "spam", "donotreply",
    "mailer", "bounce", "auto", "autoreply",
    "unsubscribe", "newsletter",
]

TRUSTED_PREFIXES = [
    "contact", "contato", "info", "hello", "hi",
    "marketing", "sales", "vendas", "comercial",
    "business", "office", "atendimento", "suporte",
    "imprensa", "press", "parceria", "partnerships",
    "geral", "admin", "diretoria",
]

# === Scoring ===
SCORE_OFFICIAL_SITE = 95
SCORE_BUSINESS_DIR = 70
SCORE_SOCIAL_MEDIA = 50
SCORE_GENERIC_SOURCE = 40
SCORE_DUCKDUCKGO = 65
SCORE_BING = 60

# === Exportacao ===
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

# === Diretorios de busca direta ===
BUSINESS_DIRECTORIES = [
    "clutch.co",
    "sortlist.com",
    "agencyspotter.com",
    "upcity.com",
    "themanifest.com",
    "expertise.com",
]
