"""Monta previa.html: o README num fundo parecido com o GitHub escuro, para conferir antes do push."""
import os, re
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md = open(os.path.join(RAIZ, "README.md"), encoding="utf-8").read()
md = re.sub(r"^## (.*)$", r'<h2 style="border:0;margin:28px 0 12px">\1</h2>', md, flags=re.M)
md = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", md)
md = re.sub(r"^(◆ .*<br>)\n(.*)$", r"<p>\1\n\2</p>", md, flags=re.M)
with open(os.path.join(RAIZ, "previa.html"), "w", encoding="utf-8") as f:
    f.write("""<!DOCTYPE html><html lang="pt-br"><meta charset="utf-8"><title>Prévia do perfil</title>
<style>body{background:#0d1117;color:#e6edf3;font-family:-apple-system,'Segoe UI',sans-serif;margin:0}
main{max-width:1012px;margin:24px auto;padding:32px;border:1px solid #30363d;border-radius:6px}
img{max-width:100%;vertical-align:middle} a{color:#4493f8} p{margin:0 0 16px}
kbd{background:#161b22;border:1px solid #30363d;border-radius:6px;padding:2px 6px;font-size:12px;line-height:2.2}</style>
<main>""" + md + "</main></html>")
print("ok: previa.html")
