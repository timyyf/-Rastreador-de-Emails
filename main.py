"""
Global Marketing Agency Finder AI v4.0
DuckDuckGo + Google Maps + APIs Gratuitas.
Rapido e com resultados reais.
"""

import sys
import time

from languages import get_language_info, build_search_queries
from search_engine import search_all
from scraper import scrape
from enricher import enrich_emails
from exporter import export_all
from history import load_searched_emails, save_emails_batch, get_history_stats, clear_history


BANNER = r"""
  ____       _                           ___              __
 / ___|  ___(_)_ __ ___   __ _ _______  / _ \ _ __   ___ / _|
| |  _ / _ \ | '_ ` _ \ / _` |_  / _ \| | | | '_ \ / _ \ |_
| |_| |  __/ | | | | | | (_| |/ /  __/| |_| | | | |  __/  _|
 \____|\___|_|_| |_| |_|\__,_/___\___| \___/|_| |_|\___|_|
  ____            _     _                         ____
 / ___|  ___ _ __(_)___| |_ ___ _ __ _ __   ___  |  _ \ _ __ ___   ___ ___  ___ ___
| |  _ / _ \ '__| / __| __/ _ \ '__| '_ \ / _ \ | |_) | '__/ _ \ / __/ _ \/ __/ __|
| |_| |  __/ |  | \__ \ ||  __/ |  | | | |  __/ |  __/| | | (_) | (_|  __/\__ \__ \
 \____|\___|_|  |_|___/\__\___|_|  |_| |_|\___| |_|   |_|  \___/ \___\___||___|___/

  v4.0 - DuckDuckGo + Google Maps + APIs Gratuitas
"""

CATEGORIES = [
    "todas as empresas",
    "agencias de publicidade",
    "agencias de marketing digital",
    "produtoras de video",
    "estudios criativos",
    "agencias de branding",
    "empresas de midia",
]


def show_countries():
    print()
    print("=" * 60)
    print("  PAISES (50+)")
    print("=" * 60)
    print("  America do Sul: Brasil, Argentina, Chile, Colombia, Peru,")
    print("    Uruguai, Equador, Venezuela, Bolivia, Paraguai, Portugal")
    print("  America do Norte: Estados Unidos, Canada, Mexico")
    print("  Europa: Reino Unido, Alemanha, Franca, Espanha, Italia,")
    print("    Holanda, Belgica, Suica, Austria, Suecia, Noruega,")
    print("    Dinamarca, Finlandia, Polonia, Rep. Checa, Romenia, Hungria, Turquia")
    print("  Asia: Japao, Coreia do Sul, China, Taiwan, India,")
    print("    Tailandia, Vietna, Indonesia, Malasia, Singapura, Filipinas")
    print("  Oriente Medio: Emirados Arabes, Arabia Saudita, Israel")
    print("  Oceania: Australia, Nova Zelandia")
    print("  Africa: Africa do Sul, Egito, Nigeria, Quenia, Marrocos")
    print("=" * 60)


def show_history_emails():
    """Mostra todos os emails do historico formatados."""
    import os
    from config import HISTORY_FILE, HISTORY_EMAILS_SIMPLE

    if not os.path.exists(HISTORY_FILE):
        print("\n  Nenhum historico encontrado.")
        return

    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]

    if not lines:
        print("\n  Historico vazio.")
        return

    print()
    print("=" * 80)
    print(f"  HISTORICO DE EMAILS ({len(lines)} total)")
    print("=" * 80)
    print(f"  {'#':<4} {'Email':<35} {'Empresa':<25} {'Data'}")
    print("-" * 80)

    for i, line in enumerate(lines, 1):
        parts = [p.strip() for p in line.split("|")]
        email = parts[0] if len(parts) > 0 else ""
        empresa = parts[1] if len(parts) > 1 else ""
        data = parts[3] if len(parts) > 3 else ""
        print(f"  {i:<4} {email[:33]:<35} {empresa[:23]:<25} {data}")

    print("-" * 80)
    print(f"  Arquivo completo: {HISTORY_FILE}")
    print(f"  Para copiar/colar: {HISTORY_EMAILS_SIMPLE}")
    print()


def get_input():
    print("=" * 60)
    print("  CONFIGURACAO")
    print("=" * 60)
    print()
    print("  1. Nova pesquisa")
    print("  2. Ver paises")
    print("  3. Ver historico de emails")
    print("  4. Limpar historico")
    print()
    opt = input("  Opcao [1]: ").strip()
    if opt == "4":
        confirm = input("\n  Tem certeza? (s/n): ").strip().lower()
        if confirm in ("s", "sim"):
            clear_history()
            print()
            print("  +------------------------------------+")
            print("  |      HISTORICO LIMPO COM SUCESSO   |")
            print("  +------------------------------------+")
            print()
        else:
            print("  Cancelado.")
        time.sleep(1)
    elif opt == "2":
        show_countries()
    elif opt == "3":
        show_history_emails()
        sys.exit(0)

    stats = get_history_stats()
    print(f"\n  Historico: {stats['total_emails']} emails | {stats['total_urls']} URLs")

    print()
    country = input("  Pais: ").strip()
    if not country:
        print("[!] Pais obrigatorio."); sys.exit(1)

    city = input("  Cidade: ").strip()
    if not city:
        print("[!] Cidade obrigatoria."); sys.exit(1)

    print()
    for i, c in enumerate(CATEGORIES, 1):
        r = " (RECOMENDADO)" if i == 1 else ""
        print(f"    {i}. {c.title()}{r}")
    cat = input("\n  Categoria [1]: ").strip()
    try:
        cat = CATEGORIES[int(cat) - 1] if cat else CATEGORIES[0]
    except:
        cat = cat if cat else CATEGORIES[0]

    print()
    print("  Fontes: DuckDuckGo + Tavily + SearchFree + Diretorios")
    print()
    max_r = input("  Max resultados [15]: ").strip()
    try:
        max_r = int(max_r) if max_r else 15
    except:
        max_r = 15

    return {"country": country, "city": city, "category": cat, "max_results": max_r}


def run(cfg):
    country = cfg["country"]
    city = cfg["city"]
    category = cfg["category"]
    max_r = cfg["max_results"]

    known = load_searched_emails()
    print(f"\n  Emails no historico: {len(known)}")

    print("\n" + "=" * 60)
    print("  PESQUISA")
    print("=" * 60)

    lang = get_language_info(country)
    print(f"  Idioma: {lang['idioma']}")

    queries = build_search_queries(country, city, category)
    print(f"  Queries: {len(queries)}")

    print("\n[1/5] Buscando empresas...")
    urls = search_all(queries, city, country, category, max_results=max_r)
    print(f"  Sites encontrados: {len(urls)}")

    if not urls:
        print("\n  ------------------------------------")
        print("  |   NENHUM SITE ENCONTRADO          |")
        print("  |   Tente outra cidade/categoria    |")
        print("  ------------------------------------")
        return

    print(f"\n[2/5] Analisando {len(urls)} sites...")
    all_contacts = []
    for i, url in enumerate(urls, 1):
        print(f"  [{i}/{len(urls)}] {url[:65]}...", end=" ")
        contacts = scrape(url, country, city)
        if contacts:
            for c in contacts:
                c["categoria"] = category.title()
                c["pais"] = country.title()
                c["cidade"] = city.title()
            all_contacts.extend(contacts)
            print(f"-> {len(contacts)} email(s)")
        else:
            print("-> 0")
        time.sleep(0.2)

    print(f"\n[3/5] Filtrando...")
    valid = [c for c in all_contacts if c.get("email") and c["email"] not in known]
    valid.sort(key=lambda x: x.get("confidence", 0), reverse=True)
    print(f"  Novos: {len(valid)}")

    if not valid:
        print("\n  ------------------------------------")
        print("  |   NENHUM EMAIL NOVO ENCONTRADO    |")
        print("  ------------------------------------")
        return

    save_emails_batch(valid)

    # Enriquecer: buscar mais emails nos mesmos dominios
    print(f"\n[4/5] Enriquecendo...")
    known_enriched = {c["email"].lower() for c in valid}
    found_emails = [c["email"].lower() for c in valid]
    new_email_candidates = enrich_emails(found_emails, city, country)

    # Verificar candidatos visitando URLs do dominio
    enriched_contacts = []
    for email in new_email_candidates:
        if email.lower() in known_enriched:
            continue
        domain = email.split("@")[1]
        # tentar visitar o dominio principal
        test_urls = [f"https://{domain}", f"http://{domain}"]
        for url in test_urls:
            contacts = scrape(url, country, city)
            for c in contacts:
                if c.get("email") and c["email"].lower() == email.lower() and c["email"] not in known:
                    c["categoria"] = category.title()
                    c["pais"] = country.title()
                    c["cidade"] = city.title()
                    enriched_contacts.append(c)
                    known_enriched.add(c["email"].lower())
            break
        time.sleep(0.2)

    if enriched_contacts:
        print(f"  +{len(enriched_contacts)} emails via enriquecimento")
        valid.extend(enriched_contacts)
        save_emails_batch(enriched_contacts)

    print(f"\n[5/5] Exportando...")
    paths = export_all(valid, country, city)

    print("\n" + "=" * 60)
    print("  RESULTADOS")
    print("=" * 60)
    print(f"  Contatos: {len(valid)}")
    print()
    for fmt, p in paths.items():
        print(f"  [{fmt.upper()}] {p}")
    print()
    print("-" * 70)
    print(f"  {'Empresa':<25} {'Email':<35} {'Conf':<6}")
    print("-" * 70)
    for c in valid[:20]:
        print(f"  {c.get('company_name','')[:23]:<25} {c.get('email','')[:33]:<35} {c.get('confidence',0)}%")
    if len(valid) > 20:
        print(f"  ... +{len(valid)-20} mais")
    print("-" * 70)

    print()
    print("  ====================================")
    print("  |         PROCESSO FINALIZADO       |")
    print("  ====================================")
    print()


def main():
    print(BANNER)
    cfg = get_input()

    print(f"\n  Pais: {cfg['country']}")
    print(f"  Cidade: {cfg['city']}")
    print(f"  Categoria: {cfg['category']}")
    print(f"  Max: {cfg['max_results']}")
    print()

    if input("  Iniciar? (s/n) [s]: ").strip().lower() in ("n", "nao"):
        return

    try:
        run(cfg)
    except KeyboardInterrupt:
        print("\n[!] Interrompido.")
    except Exception as e:
        print(f"\n[!] Erro: {e}")
        raise


if __name__ == "__main__":
    main()
