# Rastreador de Emails - Marketing Agency Finder

Programa em Python que busca emails reais de empresas (agencias de publicidade, marketing, produtoras de video, etc.) em 50+ paises.

## Como funciona

1. Voce informa o **pais**, **cidade** e **categoria** de empresas
2. O programa busca na web usando multiplos motores
3. Encontra emails reais de contato das empresas
4. Exporta os resultados em Markdown, CSV e JSON

## Motores de busca

- **DuckDuckGo** - busca principal
- **Tavily** - API keyless para buscas complementares
- **SearchFree** - API gratuita
- **Diretorios de empresas** - Clutch, Sortlist, Goodtal

## Recursos

- **50+ paises** com termos de busca localizados (portugues, ingles, japones, arabe, etc.)
- **Enriquecimento** - busca emails adicionais nos mesmos dominios
- **Historico** - salva emails encontrados para evitar buscas repetidas
- **Filtro inteligente** - remove emails genericos (noreply@, mailer-daemon@, etc.)
- **Exportacao** - Markdown, CSV, JSON com dados da empresa

## Arquivos de saida

- `history/emails.txt` - lista simples para copiar/colar
- `history/emails-empresas.txt` - email | empresa | fonte | data
- `output/` - relatorios exportados

## Como usar

```bash
# Instalar dependencias
pip install -r requirements.txt

# Executar
python main.py

# Ou pelo Windows
iniciar.bat
```

## Estrutura do projeto

```
├── main.py          # Interface CLI
├── search_engine.py # Motores de busca (DDG, Tavily, etc.)
├── scraper.py       # Extracao de emails dos sites
├── enricher.py      # Enriquecimento de emails
├── languages.py     # 50+ paises com idiomas
├── exporter.py      # Exportacao MD/CSV/JSON
├── history.py       # Sistema de historico
├── config.py        # Configuracoes globais
└── models.py        # Modelo de dados
```

## Requisitos

- Python 3.8+
- Dependencias: `requests`, `beautifulsoup4`, `lxml`, `ddgs`, `tavily-python`
