"""Controle structurel du site genere : balises equilibrees, encodage, contenu cle."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

p = Path(r"D:\Projects\gen_ai_robot_pendulum_deepseek\index.html")
raw = p.read_bytes()
text = raw.decode("utf-8")  # leve si l'encodage est casse

VOID = {"br", "hr", "img", "meta", "link", "input", "source", "area", "base", "col", "embed", "track", "wbr"}


class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"fermeture orpheline </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.errors.append(f"<{self.stack[-1]}> non fermee avant </{tag}>")
                    self.stack.pop()
                self.stack.pop()
            else:
                self.errors.append(f"fermeture sans ouverture </{tag}>")


c = Checker()
c.feed(text)
for t in c.stack:
    c.errors.append(f"<{t}> jamais fermee")

print(f"taille          : {len(raw)/1024:.0f} Ko")
print(f"caracteres      : {len(text)}")
print(f"balises en pile : {len(c.stack)}")

# encodage : presence de caracteres accentues corrects
accented = len(re.findall(r"[éèàçùâêîôûëïüœ]", text))
print(f"accents corrects: {accented}")

# residus markdown
residual = {
    "gras **": len(re.findall(r"\*\*[A-Za-zÀ-ÿ]", text)),
    "italique _x_": len(re.findall(r"(?<![\w])_[A-Za-zÀ-ÿ][^_\n]{0,40}_(?![\w])", text)),
    "tableau |": len([l for l in text.splitlines() if l.startswith("|")]),
    "callout [!": text.count("[!"),
    "titre ##": len([l for l in text.splitlines() if l.startswith("##")]),
}
print("residus markdown:", residual)

sections = re.findall(r'<section id="([^"]+)"', text)
print(f"sections        : {len(sections)} -> {', '.join(sections)}")

checks = {
    "hero": 'class="hero"' in text,
    "sommaire": 'class="toc"' in text,
    "tableaux": text.count('class="tw"') >= 70,
    "diagrammes": text.count('class="mermaid"') >= 7,
    "encadres": text.count('class="callout') >= 18,
    "sources": text.count("<details") >= 4,
    "telechargements": all(f in text for f in ["04-stm32wb5m-pins-allocations.txt", "05-stm32wb5m.ioc", "cablage_robot_pendule.pptx"]),
}
for k, v in checks.items():
    print(f"  {'OK ' if v else 'KO '} {k}")

ok = not c.errors and not any(residual.values()) and all(checks.values())
if c.errors:
    print("\nERREURS DE STRUCTURE:")
    for e in c.errors[:20]:
        print("  -", e)
print("\nRESULTAT:", "OK" if ok else "A CORRIGER")
sys.exit(0 if ok else 1)
