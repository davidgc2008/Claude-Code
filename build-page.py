"""Genera phonebox-inicio.json a partir de index.html para importarlo en PhoneBox (Pages > Import).

Uso: python build-page.py
"""
import base64
import json
import pathlib
import re

here = pathlib.Path(__file__).parent
html = (here / "index.html").read_text(encoding="utf-8")

m = re.search(r"<!-- PHONEBOX:START.*?-->\s*(.*?)\s*<!-- PHONEBOX:END -->", html, re.S)
if not m:
    raise SystemExit("No se encuentran las marcas PHONEBOX:START / PHONEBOX:END en index.html")
widget_html = m.group(1)

# El widget no puede leer archivos del PC: cada fuente de fonts/ se incrusta como data: URI.
for font in sorted((here / "fonts").glob("*.woff2")):
    ref = f'url("fonts/{font.name}")'
    if ref in widget_html:
        data = base64.b64encode(font.read_bytes()).decode("ascii")
        widget_html = widget_html.replace(ref, f'url("data:font/woff2;base64,{data}")')

page = {
    "phonebox": "pages",
    "version": 1,
    "pages": [
        {
            "title": "Inicio",
            "icon": "🏠",
            # sin margen de página ni separación: el widget llena toda la pantalla
            "appearance": {"pagePadding": 0, "gap": 0},
            "widgets": [
                {
                    "type": "html",
                    "x": 0, "y": 0, "w": 12, "h": 6,
                    "options": {"html": widget_html, "url": "", "transparent": True},
                    "appearance": {"padding": 0, "radius": 0, "border": False, "shadow": False},
                }
            ],
        }
    ],
}

out = here / "phonebox-inicio.json"
out.write_text(json.dumps(page, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Generado {out.name} ({len(widget_html)} caracteres de HTML)")
