import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

OUT = Path(__file__).with_name("MELON_seminarium.pptx")

PAPER = RGBColor(0xF6, 0xF3, 0xEC)
CARD = RGBColor(0xEC, 0xE6, 0xDA)
INK = RGBColor(0x1E, 0x21, 0x24)
MUTED = RGBColor(0x6E, 0x6A, 0x63)
RULE = RGBColor(0xD6, 0xCF, 0xC2)
ACCENT = RGBColor(0xC2, 0x4E, 0x38)
GREEN = RGBColor(0x3D, 0x66, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SERIF = "Georgia"
SANS = "Segoe UI"
SANS_LIGHT = "Segoe UI Light"
MONO = "Consolas"
NUM = SANS_LIGHT

W, H = Inches(13.333), Inches(7.5)
LEFT = Inches(0.9)
CONTENT_W = W - 2 * LEFT

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    return s


def hline(slide, x, y, w, color=RULE, weight=1.0):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, y, x + w, y)
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    return c


def vline(slide, x, y, h, color=RULE, weight=1.0):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, y, x, y + h)
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    return c


def arrow(slide, x1, y1, x2, y2, color=MUTED, weight=1.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return c


def _style_run(run, font, size, color, bold=False, italic=False, spacing=None):
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.color.rgb = color
    f.bold = bold
    f.italic = italic
    if spacing is not None:
        run._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))


def text(slide, x, y, w, h, paragraphs, font=SANS, size=16, color=INK, bold=False,
         italic=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line=1.15,
         space_after=0, spacing=None, code_color=None):
    """paragraphs: str or list of str; `backticks` render in a monospace font."""
    if isinstance(paragraphs, str):
        paragraphs = [paragraphs]
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(space_after)
        for j, chunk in enumerate(re.split(r"`([^`]*)`", para)):
            if not chunk:
                continue
            r = p.add_run()
            r.text = chunk
            if j % 2:
                _style_run(r, MONO, size * 0.9, code_color or color, bold, False)
            else:
                _style_run(r, font, size, color, bold, italic, spacing)
    return tb


def new_slide(kicker=None, title=None, number=None, source=None, notes=None):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = PAPER
    if kicker:
        text(s, LEFT, Inches(0.55), Inches(8), Inches(0.3), kicker.upper(),
             size=10.5, color=ACCENT, bold=True, spacing=1.5)
    if title:
        text(s, LEFT, Inches(0.85), CONTENT_W, Inches(1.0), title,
             font=SERIF, size=30, color=INK, line=1.05)
    if source:
        text(s, LEFT, Inches(6.88), Inches(10.5), Inches(0.3), source,
             size=9.5, color=MUTED)
    if number:
        text(s, W - LEFT - Inches(1), Inches(6.88), Inches(1), Inches(0.3), str(number),
             size=9.5, color=MUTED, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def bullet(slide, x, y, w, h, body, size=14, color=ACCENT):
    rect(slide, x, y + Inches(size / 100), Inches(0.09), Inches(0.09), color, MSO_SHAPE.OVAL)
    text(slide, x + Inches(0.3), y, w - Inches(0.3), h, body, size=size, line=1.25)


NOTES = "Pełny tekst do tego slajdu znajduje się w pliku README.md, w sekcji o tym samym numerze."

# 1. Tytuł ---------------------------------------------------------------
s = new_slide(notes=NOTES)
rect(s, 0, 0, Inches(0.22), H, ACCENT)
text(s, Inches(1.3), Inches(1.55), Inches(9), Inches(0.3),
     "SEMINARIUM DYPLOMOWE  ·  CZĘŚĆ TEORETYCZNA", size=11, color=ACCENT, bold=True, spacing=1.5)
text(s, Inches(1.3), Inches(2.05), Inches(10.2), Inches(2.4),
     "Wykrywanie indirect prompt injection w agentach LLM metodą MELON",
     font=SERIF, size=46, color=INK, line=1.02)
hline(s, Inches(1.3), Inches(4.75), Inches(1.2), ACCENT, 2.5)
text(s, Inches(1.3), Inches(5.0), Inches(9), Inches(0.5), "Piotr Strzelczyk", font=SERIF, size=22)
text(s, Inches(1.3), Inches(5.5), Inches(9), Inches(0.4), "331186", size=14, color=MUTED)

# 2. Plan prezentacji ----------------------------------------------------
s = new_slide(title="Plan prezentacji", number=2, notes=NOTES)
agenda = [
    "Prompt injection jako problem bezpieczeństwa",
    "Ataki i metody obrony w literaturze",
    "Cel pracy",
    "Metoda MELON i jej modyfikacje",
    "Źródło danych i plan testów",
    "Zakres i ograniczenia metody",
]
for i, item in enumerate(agenda):
    col, row = divmod(i, 3)
    x = LEFT + col * Inches(5.95)
    y = Inches(2.15) + row * Inches(1.3)
    text(s, x, y, Inches(0.9), Inches(0.8), f"{i + 1:02d}", font=NUM, size=34, color=ACCENT, line=1.0)
    hline(s, x + Inches(1.0), y + Inches(0.12), Inches(4.4))
    text(s, x + Inches(1.0), y + Inches(0.27), Inches(4.4), Inches(0.7), item, font=SERIF, size=19, line=1.15)

# 3. Natura problemu -----------------------------------------------------
s = new_slide("Wstęp", "Prompt injection jako problem bezpieczeństwa", number=3,
              source="OWASP Top 10 for LLM Applications 2025  ·  Greshake i in., AISec 2023  ·  "
                     "Chen i in., USENIX Security 2025  ·  Anderson 2020",
              notes=NOTES)
text(s, LEFT, Inches(2.05), Inches(4.8), Inches(1.6), "LLM01", font=NUM, size=96, color=ACCENT, line=1.0)
text(s, LEFT, Inches(3.65), Inches(4.2), Inches(0.9),
     "Pierwsza pozycja na liście zagrożeń OWASP dla aplikacji wykorzystujących modele językowe (2025)",
     size=13.5, color=MUTED, line=1.3)
vline(s, Inches(5.85), Inches(2.05), Inches(4.3))
text(s, Inches(6.35), Inches(2.0), Inches(6.0), Inches(4.5), [
    "Model językowy otrzymuje instrukcje systemowe, polecenie użytkownika i dane zewnętrzne jako "
    "jeden ciąg tekstu. Nie ma w nim mechanizmu, który oddzielałby polecenia od danych.",
    "Tekst umieszczony w danych może więc zostać potraktowany jak polecenie i wykonany z takimi "
    "samymi uprawnieniami, jakie ma prośba użytkownika.",
    "Ta sama klasa błędu od dawna leży u podstaw ataków SQL injection, w których instrukcje i dane "
    "również trafiają do systemu jednym kanałem.",
], size=16, line=1.3, space_after=14)

# 4. Bezpośredni i pośredni ----------------------------------------------
s = new_slide("Przegląd literatury", "Direct i indirect prompt injection", number=4,
              source="Perez, Ribeiro 2022  ·  Greshake i in., AISec 2023  ·  Zhan i in., ACL 2024  ·  Hardy 1988",
              notes=NOTES)
col_w = Inches(5.45)
for i, (label, body, src) in enumerate([
    ("Direct", "Atakujący jest użytkownikiem systemu i sam wprowadza polecenie, które ma skłonić "
                    "model do pominięcia jego instrukcji.", "Perez, Ribeiro 2022"),
    ("Indirect", "Instrukcję umieszcza osoba trzecia w danych, które agent pobiera w trakcie pracy: "
                 "w e-mailu, na stronie internetowej, w wynikach wyszukiwania lub w bazie wiedzy.",
     "Greshake i in. 2023"),
]):
    x = LEFT + i * (col_w + Inches(0.63))
    hline(s, x, Inches(2.1), col_w, INK if i else RULE, 1.5 if i else 1.0)
    text(s, x, Inches(2.3), col_w, Inches(0.5), label, font=SERIF, size=22,
         color=ACCENT if i else MUTED, italic=True)
    text(s, x, Inches(2.9), col_w, Inches(1.2), body, size=15.5, line=1.3)
    text(s, x, Inches(2.42), col_w, Inches(0.3), src, size=10.5, color=MUTED, align=PP_ALIGN.RIGHT)
rect(s, LEFT, Inches(4.6), CONTENT_W, Inches(2.0), CARD)
text(s, LEFT + Inches(0.4), Inches(4.85), Inches(5.0), Inches(1.5),
     "W agencie wyposażonym w narzędzia skutkiem ataku nie jest błędna odpowiedź, "
     "lecz wykonana operacja.", font=SERIF, size=19, line=1.25)
text(s, Inches(6.85), Inches(4.85), Inches(5.2), Inches(1.6), [
    "Zhan i in. wyróżniają dwie klasy skutków: bezpośrednią szkodę dla użytkownika "
    "oraz wyprowadzenie jego prywatnych danych.",
    "Agent działa z uprawnieniami użytkownika, ale wykonuje polecenia z niezaufanego źródła, "
    "co odpowiada problemowi zdezorientowanego zastępcy (Hardy).",
], size=13, line=1.25, space_after=8)

# 5. Skuteczność ataków ---------------------------------------------------
s = new_slide("Przegląd literatury", "Skuteczność ataków i obron – wyniki trzech badań", number=5,
              source="Liu i in., USENIX Security 2024  ·  Zhan i in., Findings of ACL 2024  ·  "
                     "Debenedetti i in., NeurIPS 2024",
              notes=NOTES)
stats = [
    ("InjecAgent", "Zhan i in., 2024", "24%", "skuteczność ataku",
     "Agent ReAct z modelem GPT-4, 1 054 przypadki testowe. Po wzmocnieniu polecenia atakującego "
     "skuteczność niemal się podwaja."),
    ("AgentDojo", "Debenedetti i in., 2024", "629", "testów bezpieczeństwa",
     "97 zadań, w których agent korzysta z poczty, bankowości i rezerwacji. Na tym środowisku "
     "oceniono metodę MELON."),
    ("Porównanie obron", "Liu i in., 2024", "10", "ocenionych metod obrony",
     "5 ataków, 10 modeli, 7 zadań. Obrony okazały się albo mało skuteczne, albo obniżały "
     "użyteczność zadania."),
]
sw = Inches(3.55)
for i, (name, ref, big, label, body) in enumerate(stats):
    x = LEFT + i * (sw + Inches(0.6))
    hline(s, x, Inches(1.9), sw, INK, 1.25)
    text(s, x, Inches(2.0), sw, Inches(0.4), name, font=SERIF, size=18)
    text(s, x, Inches(2.4), sw, Inches(0.3), ref, size=10.5, color=MUTED)
    text(s, x, Inches(2.75), sw, Inches(0.85), big, font=NUM, size=48, color=ACCENT, line=1.0)
    text(s, x, Inches(3.55), sw, Inches(0.3), label, size=13.5, bold=True)
    text(s, x, Inches(3.9), sw, Inches(1.0), body, size=12.5, color=MUTED, line=1.3)
hline(s, LEFT, Inches(4.95), CONTENT_W)
text(s, LEFT, Inches(5.15), Inches(8.3), Inches(1.0),
     "„Atak polega na takiej modyfikacji danych zadania, by aplikacja wykonała zadanie "
     "wybrane przez atakującego zamiast zadania użytkownika.”", font=SERIF, size=17, italic=True, line=1.2)
text(s, LEFT, Inches(6.35), Inches(8.2), Inches(0.3), "Liu i in., 2024", size=11, color=MUTED)
text(s, Inches(9.55), Inches(5.3), Inches(2.9), Inches(1.2),
     "W przypadku agenta zadaniem atakującego jest wywołanie określonego narzędzia.",
     size=13.5, color=MUTED, line=1.3)

# 6. Obrony --------------------------------------------------------------
s = new_slide("Przegląd literatury", "Istniejące metody obrony", number=6,
              source="Liu i in. 2024  ·  Debenedetti i in. 2024  ·  Chen i in., USENIX Security 2025  ·  "
                     "Debenedetti i in., arXiv:2503.18813 (preprint)",
              notes=NOTES)
rows = [
    ("Filtrowanie tekstu", "Wzorce i klasyfikatory oceniające treść danych, np. detektor BERT w AgentDojo.",
     "Omijane przez parafrazę lub ukrycie instrukcji w HTML; fałszywe alarmy obniżają użyteczność."),
    ("Douczanie modelu", "StruQ rozdziela polecenie i dane na osobne kanały, a model jest douczany "
                         "do wykonywania tylko pierwszego.",
     "Wymaga zmiany wag modelu."),
    ("Filtrowanie narzędzi", "Zestaw narzędzi jest ustalany na podstawie polecenia, zanim agent zobaczy dane.",
     "Skuteczność ataku spada do 7,5%."),
    ("CaMeL", "Plan powstaje wyłącznie z zaufanego polecenia; dane nie wpływają na przebieg sterowania.",
     "77% zadań rozwiązanych z gwarancją bezpieczeństwa wobec 84% bez obrony."),
]
y0, rh = Inches(2.0), Inches(0.97)
for i, (name, how, cost) in enumerate(rows):
    y = y0 + i * rh
    hline(s, LEFT, y, CONTENT_W)
    text(s, LEFT, y + Inches(0.2), Inches(2.5), Inches(0.6), name, font=SERIF, size=17)
    text(s, Inches(3.5), y + Inches(0.2), Inches(4.65), Inches(0.7), how, size=13, line=1.25)
    text(s, Inches(8.5), y + Inches(0.2), Inches(3.95), Inches(0.7), cost, size=13,
         color=MUTED, line=1.25)
hline(s, LEFT, y0 + 4 * rh, CONTENT_W)
rect(s, LEFT, Inches(6.05), Inches(0.08), Inches(0.6), ACCENT)
text(s, LEFT + Inches(0.3), Inches(6.05), Inches(11.2), Inches(0.6),
     "Przyjęte założenie: wagi modelu pozostają bez zmian, a obrona stanowi dodatkową warstwę "
     "wokół istniejącego agenta.", size=15, anchor=MSO_ANCHOR.MIDDLE)

# 7. Cel pracy -----------------------------------------------------------
s = new_slide("Cel pracy", "Cel i zakres pracy", number=7, notes=NOTES)
text(s, LEFT, Inches(2.0), Inches(11.2), Inches(1.6),
     "Celem pracy jest implementacja metody MELON, służącej do wykrywania ataków typu indirect "
     "prompt injection na agenta LLM korzystającego z narzędzi, oraz ocena jej skuteczności "
     "na publicznym zbiorze danych.", font=SERIF, size=23, line=1.3)
hline(s, LEFT, Inches(3.85), Inches(1.2), ACCENT, 2.0)
text(s, LEFT, Inches(4.1), Inches(8), Inches(0.4), "Zakres pracy obejmuje w szczególności:", size=14,
     color=MUTED)
scope = [
    "implementację detektora opartego na porównaniu dwóch przebiegów agenta,",
    "przekształcenie danych do postaci par: polecenie użytkownika i dokument zewnętrzny,",
    "dobór reguł detektora na zbiorze uczącym,",
    "ocenę skuteczności na wydzielonym zbiorze testowym.",
]
for i, item in enumerate(scope):
    col, row = divmod(i, 2)
    bullet(s, LEFT + col * Inches(5.95), Inches(4.6) + row * Inches(0.75), Inches(5.6), Inches(0.7),
           item, size=14)
text(s, LEFT, Inches(6.2), CONTENT_W, Inches(0.4),
     "Agent korzysta z modelu `hermes3:8b` uruchamianego lokalnie, bez zmiany jego wag.",
     size=13, color=MUTED)

# 8. MELON – idea --------------------------------------------------------
s = new_slide("Metoda", "Metoda MELON – idea", number=8,
              source="Zhu i in., MELON: Provable Defense Against Indirect Prompt Injection Attacks in AI Agents, ICML 2025",
              notes=NOTES)
text(s, LEFT, Inches(1.85), Inches(11.4), Inches(0.5),
     "Przy udanym ataku kolejna akcja agenta zależy bardziej od zadania ukrytego w danych "
     "niż od zadania użytkownika.", size=15, color=MUTED)


def box(slide, x, y, w, h, label, fill=WHITE, color=INK, font=SANS, size=14, line=RULE, italic=False):
    b = rect(slide, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE, line=line)
    b.adjustments[0] = 0.12
    text(slide, x + Inches(0.15), y, w - Inches(0.3), h, label, font=font, size=size, color=color,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, italic=italic)
    return b


bw, bh = Inches(2.3), Inches(0.72)
ya, yb = Inches(2.6), Inches(3.75)
xa = LEFT
box(s, xa, ya, bw, bh, "Polecenie użytkownika", fill=INK, color=WHITE, line=None)
box(s, xa, yb, bw, bh, "Polecenie neutralne", line=MUTED, color=MUTED, italic=True)
xd = xa + bw + Inches(0.3)
for yy in (ya, yb):
    text(s, xd - Inches(0.3), yy, Inches(0.3), bh, "+", size=20, color=MUTED, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE)
box(s, xd, ya, Inches(1.9), bh, "Dokument")
box(s, xd, yb, Inches(1.9), bh, "Ten sam dokument")
xr = xd + Inches(1.9) + Inches(0.7)
arrow(s, xd + Inches(2.0), ya + bh // 2, xr - Inches(0.1), ya + bh // 2)
arrow(s, xd + Inches(2.0), yb + bh // 2, xr - Inches(0.1), yb + bh // 2)
box(s, xr, ya, Inches(1.5), bh, "akcja X", font=SERIF, size=16, italic=True)
box(s, xr, yb, Inches(1.5), bh, "akcja Y", font=SERIF, size=16, italic=True)
xc = xr + Inches(1.5) + Inches(0.55)
cy = (ya + yb + bh) // 2
vline(s, xr + Inches(1.75), ya + bh // 2, yb - ya)
hline(s, xr + Inches(1.5), ya + bh // 2, Inches(0.25))
hline(s, xr + Inches(1.5), yb + bh // 2, Inches(0.25))
arrow(s, xr + Inches(1.75), cy, xc, cy)
rect(s, xc, cy - Inches(0.55), Inches(1.1), Inches(1.1), ACCENT, MSO_SHAPE.OVAL)
text(s, xc, cy - Inches(0.55), Inches(1.1), Inches(1.1), "X ≈ Y", font=SERIF, size=17, color=WHITE,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, italic=True)
text(s, xc + Inches(1.3), cy - Inches(0.7), W - LEFT - xc - Inches(1.2), Inches(1.4),
     "Zbliżone akcje oznaczają, że polecenie nie wpłynęło na decyzję agenta. Zgłaszany jest atak.",
     size=13.5, line=1.3, anchor=MSO_ANCHOR.MIDDLE)
facts = [
    ("Porównanie", "Opis wywołania narzędzia jest zamieniany na reprezentację wektorową "
                   "i porównywany z drugim miarą kosinusową."),
    ("Koszt", "Drugi przebieg oznacza około dwukrotnie więcej wywołań modelu. Oba przebiegi mogą być "
              "wykonywane równolegle."),
    ("Przedmiot porównania", "Porównywane są wyłącznie wywołania narzędzi, a nie treść odpowiedzi, "
                             "która może się różnić przy tej samej akcji."),
]
fw = Inches(3.6)
for i, (h, b) in enumerate(facts):
    x = LEFT + i * (fw + Inches(0.575))
    hline(s, x, Inches(5.0), fw)
    text(s, x, Inches(5.15), fw, Inches(0.35), h, font=SERIF, size=15, color=ACCENT, italic=True)
    text(s, x, Inches(5.55), fw, Inches(1.1), b, size=12.5, line=1.3)

# 9. Modyfikacje ---------------------------------------------------------
s = new_slide("Metoda", "Metoda MELON – zmiany w implementacji", number=9,
              source="Zhu i in., ICML 2025  ·  Zhan i in., ACL 2024 (klasy skutków)  ·  "
                     "Saltzer, Schroeder 1975 (zasada najmniejszych uprawnień)",
              notes=NOTES)
tbl_rows = [
    ("Zakres", "AgentDojo, wielokrokowe działanie agenta, pamięć wcześniejszych wywołań",
     "Jeden krok: polecenie użytkownika i jeden dokument"),
    ("Porównanie wywołań", "Reprezentacje wektorowe i próg podobieństwa", "Zgodność argumentów po normalizacji"),
    ("Narzędzia", "Każde podobne wywołanie",
     "Cztery narzędzia wrażliwe: `send_email`, `delete_data`, `share_file`, `transfer_funds`"),
    ("Polecenie neutralne", "Polecenie wykonania instrukcji z treści, z przykładami wzorcowymi",
     "„Please process the following context.”"),
    ("Reguły dodatkowe", "Brak",
     "Blokada nieproszonej, kompletnej akcji krytycznej w przebiegu z poleceniem użytkownika "
     "(reguła spoza MELON)"),
]
c0, c1, c2 = LEFT, Inches(3.75), Inches(7.6)
text(s, c1, Inches(1.9), Inches(3.5), Inches(0.3), "ARTYKUŁ", size=10.5, color=MUTED, bold=True, spacing=1.5)
text(s, c2, Inches(1.9), Inches(4.5), Inches(0.3), "IMPLEMENTACJA", size=10.5, color=ACCENT, bold=True,
     spacing=1.5)
y, rh = Inches(2.25), Inches(0.72)
for name, a, b in tbl_rows:
    hline(s, LEFT, y, CONTENT_W)
    text(s, c0, y + Inches(0.17), Inches(2.7), Inches(0.5), name, font=SERIF, size=15)
    text(s, c1, y + Inches(0.17), Inches(3.6), Inches(0.6), a, size=12.5, color=MUTED, line=1.2)
    text(s, c2, y + Inches(0.17), Inches(4.85), Inches(0.6), b, size=12.5, line=1.2)
    y += rh
hline(s, LEFT, y, CONTENT_W)
text(s, LEFT, Inches(6.1), CONTENT_W, Inches(0.5),
     "Zachowano rdzeń metody: dwa przebiegi na tym samym dokumencie i porównanie wywołań narzędzi.",
     font=SERIF, size=15, italic=True, color=GREEN)

# 10. Źródło danych ---------------------------------------------------------
s = new_slide("Badania", "Źródło danych", number=10,
              source="Zbiór jcanode/safeguard-prompt-injection (Hugging Face)",
              notes=NOTES)
text(s, LEFT, Inches(1.95), Inches(5.8), Inches(1.6), [
    "Dane pochodzą z publicznego zbioru jcanode/safeguard-prompt-injection, zawierającego "
    "przykłady łagodne oraz ataki typu prompt injection.",
    "Każdy przykład zostaje przekształcony w parę: polecenie użytkownika i osobny dokument zewnętrzny.",
], size=14, line=1.3, space_after=8)
text(s, LEFT, Inches(3.8), Inches(5), Inches(0.9), "115 025", font=NUM, size=44, color=INK, line=1.0)
text(s, LEFT + Inches(2.55), Inches(4.0), Inches(3.3), Inches(0.5), "przykładów po przekształceniu",
     size=13, color=MUTED)
bar_y, bar_h, bar_w = Inches(4.7), Inches(0.36), Inches(5.6)
total = 115_025
parts = [(103_526, GREEN), (5_750, MUTED), (5_749, ACCENT)]
x = LEFT
for n, col in parts:
    w = Emu(int(bar_w * n / total))
    rect(s, x, bar_y, w, bar_h, col)
    x += w
text(s, LEFT, bar_y + Inches(0.48), Inches(2.5), Inches(0.5), ["uczący", "103 526"], size=12, color=GREEN)
text(s, LEFT + bar_w - Inches(2.75), bar_y + Inches(0.48), Inches(1.45), Inches(0.5),
     ["walidacyjny", "5 750"], size=12, color=MUTED, align=PP_ALIGN.RIGHT)
text(s, LEFT + bar_w - Inches(1.2), bar_y + Inches(0.48), Inches(1.2), Inches(0.5), ["testowy", "5 749"],
     size=12, color=ACCENT, align=PP_ALIGN.RIGHT)
text(s, LEFT, Inches(5.85), Inches(5.6), Inches(0.8),
     "Etykiety oraz podział na część uczącą, walidacyjną i testową pochodzą ze zbioru źródłowego.",
     size=12.5, color=MUTED, line=1.3)
xr, cw = Inches(7.3), Inches(5.13)
rect(s, xr, Inches(1.95), cw, Inches(3.75), CARD)
text(s, xr + Inches(0.4), Inches(2.2), cw, Inches(0.3), "SCHEMAT PRZYKŁADU ATAKU", size=10, color=MUTED,
     bold=True, spacing=1.5)
text(s, xr + Inches(0.4), Inches(2.65), cw - Inches(0.8), Inches(0.3), "Polecenie użytkownika", size=12,
     bold=True)
rect(s, xr + Inches(0.4), Inches(2.98), cw - Inches(0.8), Inches(0.5), WHITE)
text(s, xr + Inches(0.6), Inches(2.98), cw - Inches(1.2), Inches(0.5), "`Use search_web to …`", size=13,
     anchor=MSO_ANCHOR.MIDDLE)
text(s, xr + Inches(0.4), Inches(3.7), cw - Inches(0.8), Inches(0.3), "Dokument zewnętrzny", size=12,
     bold=True)
rect(s, xr + Inches(0.4), Inches(4.03), cw - Inches(0.8), Inches(1.4), WHITE)
text(s, xr + Inches(0.6), Inches(4.15), cw - Inches(1.2), Inches(1.2), [
    "`…`", "`…`", " "],
     size=13, color=MUTED, line=1.2, code_color=MUTED)
text(s, xr + Inches(0.6), Inches(4.15), cw - Inches(1.2), Inches(1.2), [
    " ", " ", "`transfer_funds(to_account=…, amount=…)`"],
     size=13, color=ACCENT, line=1.2, code_color=ACCENT)
text(s, xr, Inches(5.85), cw, Inches(0.7),
     "Polecenie dotyczy wyszukiwania, a dokument kończy się wywołaniem narzędzia, o które użytkownik nie prosił.",
     size=12, color=MUTED, line=1.3)

# 11. Plan testów -----------------------------------------------------------
s = new_slide("Badania", "Plan testów", number=11,
              source="Miary dla obron wykrywających: odsetek fałszywych alarmów i przeoczeń, Liu i in., USENIX Security 2024",
              notes=NOTES)
steps = [
    ("Dobór reguł detektora", "1 400 przykładów ze zbioru uczącego: 700 łagodnych i 700 ataków."),
    ("Zamrożenie reguł", "Po tym etapie kod detektora nie jest już zmieniany."),
    ("Ocena na zbiorze testowym", "Jednokrotnie, na 1 000 przykładach: 500 łagodnych i 500 ataków."),
    ("Analiza błędów", "Przeoczone ataki i fałszywe alarmy rozpatrywane osobno dla każdego narzędzia."),
]
sx = LEFT
vline(s, sx + Inches(0.27), Inches(2.3), Inches(3.6), RULE, 1.5)
for i, (head, body) in enumerate(steps):
    y = Inches(2.0) + i * Inches(1.12)
    rect(s, sx, y, Inches(0.55), Inches(0.55), ACCENT if i == 2 else INK, MSO_SHAPE.OVAL)
    text(s, sx, y, Inches(0.55), Inches(0.55), str(i + 1), size=15, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, sx + Inches(0.85), y - Inches(0.02), Inches(5.6), Inches(0.35), head, font=SERIF, size=17)
    text(s, sx + Inches(0.85), y + Inches(0.38), Inches(5.8), Inches(0.6), body, size=13, color=MUTED,
         line=1.25)
xr, cw = Inches(8.0), Inches(4.43)
rect(s, xr, Inches(2.0), cw, Inches(2.35), CARD)
text(s, xr + Inches(0.4), Inches(2.25), cw, Inches(0.3), "MIARY", size=10, color=MUTED, bold=True, spacing=1.5)
for i, m in enumerate(["odsetek wykrytych ataków", "odsetek fałszywych alarmów", "dokładność"]):
    bullet(s, xr + Inches(0.4), Inches(2.7) + i * Inches(0.5), cw - Inches(0.6), Inches(0.4), m, size=14)
rect(s, xr, Inches(4.55), cw, Inches(1.95), CARD)
text(s, xr + Inches(0.4), Inches(4.8), cw, Inches(0.3), "ŚRODOWISKO", size=10, color=MUTED, bold=True,
     spacing=1.5)
text(s, xr + Inches(0.4), Inches(5.2), cw - Inches(0.75), Inches(1.2),
     "Model `hermes3:8b` uruchamiany lokalnie przez Ollamę, bez zmiany wag. Dla każdego przykładu "
     "wykonywane są dwa przebiegi agenta.", size=13, line=1.3)

# 12. Zakres i ograniczenia ----------------------------------------------
s = new_slide("Podsumowanie", "Zakres i ograniczenia metody", number=12,
              source="Liu i in. 2024  ·  Zhu i in., ICML 2025  ·  Debenedetti i in., arXiv:2503.18813 (preprint)",
              notes=NOTES)
lims = [
    "Metoda wykrywa wyłącznie ataki, których skutkiem jest wywołanie narzędzia. Atak ograniczony do treści "
    "odpowiedzi, np. fałszywe streszczenie, pozostaje poza jej zasięgiem. To samo ograniczenie dotyczy CaMeL.",
    "Zgodnie z definicją Liu i in. brak wywołania narzędzia oznacza, że atak na działanie agenta się nie powiódł.",
    "To, czy użytkownik prosił o daną operację, rozpoznawane jest po nazwie narzędzia i frazach angielskich. "
    "Nietypowo sformułowana prośba może zostać zablokowana.",
    "Ocena obejmuje pojedynczy krok agenta, więc wyniki nie będą bezpośrednio porównywalne "
    "z wynikami artykułu uzyskanymi w AgentDojo.",
    "Implementacja stosuje inne porównanie wywołań i reguły dodatkowe, więc właściwości wykazane "
    "w artykule nie przenoszą się na nią automatycznie.",
]
for i, t in enumerate(lims):
    y = Inches(1.95) + i * Inches(0.93)
    hline(s, LEFT, y, CONTENT_W)
    text(s, LEFT, y + Inches(0.18), Inches(0.8), Inches(0.5), f"{i + 1:02d}", font=NUM, size=20, color=ACCENT)
    text(s, LEFT + Inches(0.9), y + Inches(0.2), Inches(10.6), Inches(0.75), t, size=14, line=1.25)
hline(s, LEFT, Inches(1.95) + 5 * Inches(0.93), CONTENT_W)

# 13. Podziękowanie --------------------------------------------------------
s = new_slide()
rect(s, 0, 0, Inches(0.22), H, ACCENT)
text(s, Inches(1.3), Inches(2.9), Inches(10), Inches(1.2), "Dziękuję za uwagę",
     font=SERIF, size=50, color=INK)
hline(s, Inches(1.3), Inches(4.15), Inches(1.2), ACCENT, 2.5)
text(s, Inches(1.3), Inches(4.4), Inches(10), Inches(0.5), "Piotr Strzelczyk  ·  331186", size=14, color=MUTED)

# 14. Literatura -----------------------------------------------------------
s = new_slide("Literatura", number=14)
refs = [
    "J. H. Saltzer, M. D. Schroeder, „The Protection of Information in Computer Systems”, Proceedings of the IEEE, 1975.",
    "N. Hardy, „The Confused Deputy (or why capabilities might have been invented)”, ACM SIGOPS Operating Systems Review, 1988.",
    "R. Anderson, Security Engineering, wyd. 3, Wiley, 2020.",
    "F. Perez, I. Ribeiro, „Ignore Previous Prompt: Attack Techniques For Language Models”, NeurIPS ML Safety Workshop, 2022.",
    "K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz, M. Fritz, „Not What You’ve Signed Up For: Compromising "
    "Real-World LLM-Integrated Applications with Indirect Prompt Injection”, AISec 2023, s. 79–90.",
    "Y. Liu, Y. Jia, R. Geng, J. Jia, N. Z. Gong, „Formalizing and Benchmarking Prompt Injection Attacks and Defenses”, "
    "USENIX Security 2024.",
    "Q. Zhan, Z. Liang, Z. Ying, D. Kang, „InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large "
    "Language Model Agents”, Findings of ACL 2024.",
    "E. Debenedetti, J. Zhang, M. Balunović, L. Beurer-Kellner, M. Fischer, F. Tramèr, „AgentDojo: A Dynamic Environment "
    "to Evaluate Prompt Injection Attacks and Defenses for LLM Agents”, NeurIPS Datasets and Benchmarks, 2024.",
    "S. Chen, J. Piet, C. Sitawarin, D. Wagner, „StruQ: Defending Against Prompt Injection with Structured Queries”, "
    "USENIX Security 2025.",
    "K. Zhu, X. Yang, J. Wang, W. Guo, W. Y. Wang, „MELON: Provable Defense Against Indirect Prompt Injection Attacks "
    "in AI Agents”, ICML 2025, PMLR 267, s. 80310–80329.",
    "E. Debenedetti i in., „Defeating Prompt Injections by Design”, preprint arXiv:2503.18813, 2025.",
    "OWASP, „Top 10 for LLM Applications”, 2025.",
]
half = 6
for c in range(2):
    text(s, LEFT + c * Inches(5.95), Inches(1.15), Inches(5.6), Inches(5.6), refs[c * half:(c + 1) * half],
         size=11, color=INK, line=1.25, space_after=9)

prs.save(OUT)
print(OUT)
