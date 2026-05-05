"""
md_to_pdf.py — Converte um arquivo Markdown para PDF sem quebras de página.

Uso:
    python md_to_pdf.py <arquivo.md> [saida.pdf]

Se o nome de saída não for informado, usa o mesmo nome do .md com extensão .pdf.

Dependências:
    pip install markdown2 playwright
    playwright install chromium
"""

import argparse
import os
import sys

import markdown2
from playwright.sync_api import sync_playwright

CSS = """
body {
    font-family: Arial, sans-serif;
    font-size: 10px;
    line-height: 1.4;
    margin: 20px 28px;
}

h1 { font-size: 16px; margin-top: 12px; margin-bottom: 6px; }
h2 { font-size: 14px; margin-top: 10px; margin-bottom: 5px; }
h3 { font-size: 12px; margin-top: 8px; margin-bottom: 4px; }

table {
    width: auto;
    min-width: 30%;
    max-width: 100%;
    border-collapse: collapse;
    font-size: 9px;
    margin: 0 0 8px 0;
}

th, td {
    padding: 2px 6px;
    border: 1px solid #ccc;
    line-height: 1.3;
}

th {
    background-color: #f0f0f0;
    font-weight: bold;
}

tr:nth-child(even) { background-color: #fafafa; }

blockquote {
    margin: 6px 0;
    padding: 4px 10px;
    border-left: 3px solid #999;
    background: #f9f9f9;
}

hr {
    border: none;
    border-top: 1px solid #ccc;
    margin: 8px 0;
}

p { margin: 4px 0; }

img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 6px 0;
}
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{content}
</body>
</html>"""


def convert(md_file: str, pdf_file: str, page_width_px: int = 794) -> None:
    md_file = os.path.abspath(md_file)
    pdf_file = os.path.abspath(pdf_file)

    with open(md_file, encoding="utf-8") as f:
        md_text = f.read()

    html_body = markdown2.markdown(
        md_text,
        extras=["tables", "fenced-code-blocks", "strike", "break-on-newline"],
    )
    title = os.path.splitext(os.path.basename(md_file))[0]
    html_full = HTML_TEMPLATE.format(title=title, css=CSS, content=html_body)

    # Salva HTML temporário na mesma pasta do .md para que caminhos relativos
    # de imagens sejam resolvidos corretamente pelo browser
    tmp_path = os.path.join(os.path.dirname(md_file), "_tmp_md_to_pdf.html")
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(html_full)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": page_width_px, "height": 800})
            page.goto(
                f"file:///{tmp_path.replace(os.sep, '/')}",
                wait_until="networkidle",
            )
            # Aguarda todas as imagens carregarem
            page.evaluate("""
                () => Promise.all(
                    Array.from(document.images).map(img =>
                        img.complete ? Promise.resolve() :
                        new Promise(r => { img.onload = r; img.onerror = r; })
                    )
                )
            """)

            content_height = page.evaluate("() => document.documentElement.scrollHeight")
            page_height_px = content_height + 40

            page.pdf(
                path=pdf_file,
                width=f"{page_width_px}px",
                height=f"{page_height_px}px",
                print_background=True,
            )
            browser.close()
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    print(f"PDF gerado: {pdf_file}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Converte Markdown para PDF sem quebras de página."
    )
    parser.add_argument("md_file", help="Arquivo .md de entrada")
    parser.add_argument(
        "pdf_file",
        nargs="?",
        help="Arquivo .pdf de saída (padrão: mesmo nome do .md)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=794,
        help="Largura da página em pixels (padrão: 794 = A4 a 96 dpi)",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.md_file):
        print(f"Erro: arquivo não encontrado: {args.md_file}", file=sys.stderr)
        sys.exit(1)

    pdf_out = args.pdf_file or os.path.splitext(args.md_file)[0] + ".pdf"
    convert(args.md_file, pdf_out, page_width_px=args.width)


if __name__ == "__main__":
    main()
