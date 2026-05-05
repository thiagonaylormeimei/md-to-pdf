# md-to-pdf

Converte arquivos Markdown para PDF em uma única página contínua (sem quebras de página), usando Playwright (Chromium) para renderização.

Imagens com caminhos relativos ao `.md` são incluídas corretamente. Tabelas, blocos de citação e código são suportados.

## Instalação

```bash
pip install -r requirements.txt
playwright install chromium
```

## Uso

```bash
# Gera arquivo.pdf no mesmo diretório do .md
python md_to_pdf.py documento.md

# Nome de saída explícito
python md_to_pdf.py documento.md saida.pdf

# Largura personalizada (padrão: 794px = A4 a 96 dpi)
python md_to_pdf.py documento.md --width 1024
```

## Dependências

- [markdown2](https://github.com/trentm/python-markdown2) — conversão de Markdown para HTML
- [Playwright](https://playwright.dev/python/) — renderização via Chromium e geração do PDF
