"""
Exportacao de resultados v4.0.
Gera Markdown, CSV e JSON.
Normaliza chaves do scraper.
"""

import os
import csv
import json
from datetime import datetime

from config import OUTPUT_DIR


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _ts():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _norm(c):
    """Normaliza dict do scraper para formato do exporter."""
    return {
        "empresa": c.get("company_name", c.get("empresa", "")),
        "categoria": c.get("categoria", c.get("category", "")),
        "pais": c.get("pais", c.get("country", "")),
        "cidade": c.get("cidade", c.get("city", "")),
        "website": c.get("website", ""),
        "email": c.get("email", ""),
        "telefone": c.get("phone", c.get("telefone", "")),
        "endereco": c.get("address", c.get("endereco", "")),
        "fonte": c.get("source", c.get("fonte", "")),
        "confianca": f"{c.get('confidence', c.get('confianca', 0))}%",
        "redes_sociais": c.get("social_media", c.get("redes_sociais", {})),
    }


def export_markdown(contacts, country, city):
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, f"relatorio_{city}_{_ts()}.md")
    lines = [
        f"# Contatos Encontrados\n",
        f"- **Pais:** {country}",
        f"- **Cidade:** {city}",
        f"- **Total:** {len(contacts)}",
        f"- **Data:** {datetime.now().strftime('%d/%m/%Y %H:%M')}\n",
        "---\n",
    ]
    for i, c in enumerate(contacts, 1):
        n = _norm(c)
        lines.append(f"## {i}. {n['empresa']}\n")
        lines.append(f"| Campo | Valor |")
        lines.append(f"|-------|-------|")
        lines.append(f"| Empresa | {n['empresa']} |")
        lines.append(f"| Categoria | {n['categoria']} |")
        lines.append(f"| Pais | {n['pais']} |")
        lines.append(f"| Cidade | {n['cidade']} |")
        lines.append(f"| Website | {n['website']} |")
        lines.append(f"| Email | **{n['email']}** |")
        lines.append(f"| Telefone | {n['telefone']} |")
        lines.append(f"| Fonte | {n['fonte']} |")
        lines.append(f"| Confianca | **{n['confianca']}** |")
        for rede, link in n.get("redes_sociais", {}).items():
            lines.append(f"| {rede.title()} | {link} |")
        lines.append(f"\n---\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def export_csv(contacts, country, city):
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, f"contatos_{city}_{_ts()}.csv")
    headers = ["empresa", "categoria", "pais", "cidade", "website",
               "email", "telefone", "endereco", "fonte", "confianca"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        for c in contacts:
            w.writerow(_norm(c))
    return path


def export_json(contacts, country, city):
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, f"contatos_{city}_{_ts()}.json")
    data = {
        "metadata": {
            "pais": country, "cidade": city,
            "total": len(contacts),
            "data": datetime.now().isoformat(),
        },
        "contatos": [_norm(c) for c in contacts],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def export_all(contacts, country, city):
    return {
        "markdown": export_markdown(contacts, country, city),
        "csv": export_csv(contacts, country, city),
        "json": export_json(contacts, country, city),
    }
