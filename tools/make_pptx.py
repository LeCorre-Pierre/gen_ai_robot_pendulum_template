"""Genere cablage_robot_pendule.pptx - aide-memoire de cablage du robot pendule (v3)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

OUT = r"D:\Projects\gen_ai_robot_pendulum_deepseek\cablage_robot_pendule.pptx"

INK = RGBColor(0x0F, 0x17, 0x2A)
BODY = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
SOFT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xD6, 0x28, 0x28)
ORANGE = RGBColor(0xEA, 0x58, 0x0C)
GREEN = RGBColor(0x15, 0x80, 0x3D)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
YELLOW = RGBColor(0xEA, 0xB3, 0x08)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)
BROWN = RGBColor(0x78, 0x35, 0x0F)
PINK = RGBColor(0xDB, 0x27, 0x77)
GREY = RGBColor(0x6B, 0x72, 0x80)
BLACKW = RGBColor(0x1A, 0x1A, 0x1A)
WHITEW = RGBColor(0xE2, 0xE8, 0xF0)

FONT = "Segoe UI"
SW, SH = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = SW
prs.slide_height = SH
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, size=14, color=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=0):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(runs, str):
        runs = [(runs, {})]
    for i, item in enumerate(runs):
        txt, opt = item if isinstance(item, tuple) else (item, {})
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opt.get("align", align)
        if spacing and i:
            p.space_before = Pt(spacing)
        r = p.add_run()
        r.text = txt
        f = r.font
        f.name = FONT
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = opt.get("color", color)
    return box


def header(slide, kicker, title, num):
    rect(slide, 0, 0, SW, Inches(0.12), fill=ACCENT)
    text(slide, Inches(0.7), Inches(0.42), Inches(10), Inches(0.3), kicker.upper(),
         size=10.5, color=ACCENT, bold=True)
    text(slide, Inches(0.7), Inches(0.70), Inches(11.5), Inches(0.6), title,
         size=29, color=INK, bold=True)
    rect(slide, Inches(0.7), Inches(6.95), Inches(11.93), Emu(9525), fill=LINE)
    text(slide, Inches(0.7), Inches(7.03), Inches(8), Inches(0.25),
         "Robot pendule inversé — aide-mémoire de câblage", size=9, color=MUTED)
    text(slide, Inches(11.6), Inches(7.03), Inches(1.03), Inches(0.25), str(num),
         size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def table(slide, x, y, w, data, widths, font_size=10.5, row_h=0.34, header_h=0.36):
    shape = slide.shapes.add_table(len(data), len(data[0]), x, y, w,
                                   Inches(header_h + row_h * (len(data) - 1)))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    for i, wd in enumerate(widths):
        tbl.columns[i].width = Inches(wd)
    for ri, row in enumerate(data):
        tbl.rows[ri].height = Inches(header_h if ri == 0 else row_h)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = INK if ri == 0 else (WHITE if ri % 2 else SOFT)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = (ri == 0)
            r.font.color.rgb = WHITE if ri == 0 else BODY
    return shape


def chip(slide, x, y, color, name, sub, w=Inches(3.7), h=Inches(1.3)):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE)
    rect(slide, x, y, Inches(0.16), h, fill=color)
    text(slide, x + Inches(0.34), y + Inches(0.2), w - Inches(0.5), Inches(0.3), name,
         size=13, color=INK, bold=True)
    text(slide, x + Inches(0.34), y + Inches(0.62), w - Inches(0.5), Inches(0.55), sub,
         size=10.5, color=MUTED)


# ---------------------------------------------------------------- 1. titre
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, fill=INK)
rect(s, 0, Inches(4.62), SW, Inches(0.06), fill=ACCENT)
text(s, Inches(0.9), Inches(1.55), Inches(11), Inches(0.4), "ASSEMBLAGE — VERSION 3.0",
     size=12, color=RGBColor(0xFB, 0x71, 0x85), bold=True)
text(s, Inches(0.9), Inches(2.0), Inches(11.5), Inches(1.2), "Câblage du robot pendule",
     size=48, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.15), Inches(11.2), Inches(0.9),
     "Robot auto-équilibré à deux roues  —  MB1292B + Motor Shield R3 + 2 motoréducteurs Pololu 37D",
     size=17, color=RGBColor(0xCB, 0xD5, 0xE1))
text(s, Inches(0.9), Inches(4.95), Inches(11), Inches(0.5),
     "4 harnais obligatoires  —  2 options  —  encodeurs matériels  —  1 règle : on ne recolore jamais un signal",
     size=14, color=RGBColor(0x94, 0xA3, 0xB8))
text(s, Inches(0.9), Inches(6.5), Inches(6), Inches(0.4), "19 novembre 2026",
     size=11, color=RGBColor(0x64, 0x74, 0x8B))

# ---------------------------------------------------------------- 2. vue d'ensemble
s = prs.slides.add_slide(BLANK)
header(s, "Vue d'ensemble", "Ce qu'il faut câbler", 2)

cards = [
    ("H1", "Alimentation", "Batterie 12 V vers bornier du shield", "2 fils", ACCENT, Inches(0.7)),
    ("H2", "Nappe shield", "11 fils vers l'en-tête Arduino", "11 fils", INK, Inches(3.7)),
    ("H3", "Moteur gauche", "Bornier A + encodeur vers D3/D9", "6 fils", INK, Inches(6.7)),
    ("H4", "Moteur droit", "Bornier B + encodeur vers CN5/CN7", "6 fils", INK, Inches(9.7)),
]
for tag, name, desc, n, col, x in cards:
    rect(s, x, Inches(1.85), Inches(2.8), Inches(1.65), fill=WHITE, line=LINE)
    rect(s, x, Inches(1.85), Inches(2.8), Inches(0.07), fill=col)
    text(s, x + Inches(0.2), Inches(2.05), Inches(2.4), Inches(0.4), tag, size=20, color=col, bold=True)
    text(s, x + Inches(0.2), Inches(2.5), Inches(2.4), Inches(0.3), name, size=12, color=INK, bold=True)
    text(s, x + Inches(0.2), Inches(2.85), Inches(2.45), Inches(0.5), desc, size=9, color=MUTED)
    text(s, x + Inches(1.95), Inches(3.2), Inches(0.65), Inches(0.25), n, size=8.5,
         color=MUTED, align=PP_ALIGN.RIGHT)

text(s, Inches(0.7), Inches(3.85), Inches(11.9), Inches(0.35), "Options", size=11, color=MUTED, bold=True)
opts = [
    ("H5", "Tension batterie", "Diviseur 100 k / 22 k vers A1", PURPLE, Inches(0.7)),
    ("H6", "IMU secondaire", "MPU-6050, I2C1 vers CN5-7 et CN5-10", ORANGE, Inches(3.85)),
]
for tag, name, desc, col, x in opts:
    rect(s, x, Inches(4.2), Inches(2.95), Inches(1.15), fill=SOFT, line=LINE)
    rect(s, x, Inches(4.2), Inches(0.13), Inches(1.15), fill=col)
    text(s, x + Inches(0.3), Inches(4.36), Inches(2.55), Inches(0.3), tag + " — " + name,
         size=11.5, color=INK, bold=True)
    text(s, x + Inches(0.3), Inches(4.78), Inches(2.55), Inches(0.4), desc, size=9.5, color=MUTED)

rect(s, Inches(7.0), Inches(4.2), Inches(5.63), Inches(1.15), fill=WHITE, line=LINE)
text(s, Inches(7.25), Inches(4.36), Inches(5.2), Inches(0.3),
     "Zéro fil de puissance à tirer vers l'Arduino", size=12, color=INK, bold=True)
text(s, Inches(7.25), Inches(4.78), Inches(5.2), Inches(0.45),
     "Le shield s'embroche nulle part : ses 8 commandes passent par la nappe H2. Seuls H1 à H4 sont à fabriquer.",
     size=9.5, color=MUTED)

text(s, Inches(0.7), Inches(5.75), Inches(11.9), Inches(0.9),
     [("Ordre de montage : ", {"bold": True, "color": INK}),
      ("1) H3 et H4 (moteurs)    2) H2 (nappe)    3) H1 (alimentation)    4) contrôles de continuité    5) mise sous tension",
       {})],
     size=11, color=BODY)

# ---------------------------------------------------------------- 3. légende couleurs
s = prs.slides.add_slide(BLANK)
header(s, "Code couleur", "Une couleur = une fonction", 3)
data = [
    (ACCENT, "+12 V puissance", "Rouge — 0,75 mm²"),
    (BLACKW, "GND puissance", "Noir — 0,75 mm²"),
    (ORANGE, "+5 V logique", "Orange — 0,25 mm²"),
    (GREY, "Signaux de la nappe", "Gris — S1 à S8"),
    (BLUE, "Vcc encodeur +5 V", "Bleu — imposé par le moteur"),
    (GREEN, "GND encodeur", "Vert — imposé par le moteur"),
    (YELLOW, "Encodeur voie A", "Jaune — imposé par le moteur"),
    (WHITEW, "Encodeur voie B", "Blanc — imposé par le moteur"),
    (PURPLE, "Mesure batterie", "Violet — option H5"),
    (BROWN, "I2C SDA", "Brun — option H6"),
    (PINK, "I2C SCL", "Rose — option H6"),
    (INK, "Référence", "Les 8 signaux gris sont repérés par manchon"),
]
for i, (col, name, sub) in enumerate(data):
    x = Inches(0.7) + (i % 4) * Inches(3.0)
    y = Inches(1.8) + (i // 4) * Inches(1.35)
    chip(s, x, y, col, name, sub, w=Inches(2.75), h=Inches(1.2))

rect(s, Inches(0.7), Inches(6.05), Inches(11.9), Inches(0.7), fill=SOFT, line=LINE)
text(s, Inches(0.85), Inches(6.15), Inches(11.6), Inches(0.55),
     [("Règle d'or : ", {"bold": True, "color": INK}),
      ("les 6 fils du moteur ont des couleurs imposées par Pololu. Toute rallonge reprend exactement ces couleurs. "
       "Les 8 signaux de la nappe sont tous gris : c'est le manchon qui identifie, pas la couleur.", {})],
     size=9.5, color=BODY)

# ---------------------------------------------------------------- 4. H1
s = prs.slides.add_slide(BLANK)
header(s, "Harnais H1", "Alimentation générale", 4)
table(s, Inches(0.7), Inches(1.8), Inches(11.9),
      [["Fil", "Couleur", "De", "Vers"],
       ["+12 V", "Rouge", "Jack DC de la batterie", "Bornier du shield, vis VIN"],
       ["0 V", "Noir", "Jack DC de la batterie", "Bornier du shield, vis GND"]],
      [1.6, 1.8, 4.2, 4.3], row_h=0.45)

rect(s, Inches(0.7), Inches(3.55), Inches(5.8), Inches(2.7), fill=SOFT, line=LINE)
text(s, Inches(0.95), Inches(3.75), Inches(5.3), Inches(0.3), "À respecter", size=13, color=INK, bold=True)
text(s, Inches(0.95), Inches(4.15), Inches(5.35), Inches(2.0),
     [("— Le bornier du shield est le point de distribution unique.", {"size": 10.5}),
      ("— Le pont Vin Connect du shield doit rester soudé : c'est lui qui alimente la carte.", {"size": 10.5}),
      ("— Fusible 5 A en série sur le +12 V (à ajouter).", {"size": 10.5}),
      ("— Longueur 300 mm, section 0,75 mm² minimum.", {"size": 10.5})],
     spacing=7)

rect(s, Inches(6.9), Inches(3.55), Inches(5.7), Inches(2.7), fill=WHITE, line=ACCENT, lw=1.5)
text(s, Inches(7.15), Inches(3.75), Inches(5.2), Inches(0.3), "Danger", size=13, color=ACCENT, bold=True)
text(s, Inches(7.15), Inches(4.15), Inches(5.2), Inches(2.0),
     [("Ne jamais connecter l'USB ST-LINK avec JP2 en position USB_STLINK alors que la batterie est branchée.",
       {"size": 10.5, "color": INK}),
      ("Procédure : batterie débranchée pour flasher, JP2 sur ARDUINO pour fonctionner.", {"size": 10.5})],
     spacing=8)

# ---------------------------------------------------------------- 5. H2
s = prs.slides.add_slide(BLANK)
header(s, "Harnais H2", "Nappe shield vers carte — 11 fils", 5)
table(s, Inches(0.7), Inches(1.75), Inches(11.9),
      [["Repère", "Fonction", "Broche shield", "Broche carte", "MCU"],
       ["S1", "PWM gauche", "D3", "A3", "PC1"],
       ["S2", "PWM droit", "D11", "D6", "PE0"],
       ["S3", "DIR gauche", "D12", "D2", "PD12"],
       ["S4", "DIR droit", "D13", "D4", "PE4"],
       ["S5", "BRAKE gauche", "D9", "D8", "PD13"],
       ["S6", "BRAKE droit", "D8", "D7", "PB2"],
       ["S7", "CS gauche", "A0", "A2", "PA5"],
       ["S8", "CS droit", "A1", "A0", "PC3"],
       ["—", "+12 V", "VIN", "VIN", "—"],
       ["—", "+5 V", "5V", "5V", "—"],
       ["—", "GND", "GND", "GND", "—"]],
      [1.1, 2.6, 2.2, 2.2, 1.5], row_h=0.31, font_size=9.5)

text(s, Inches(0.7), Inches(6.1), Inches(11.9), Inches(0.7),
     [("Les noms ne correspondent plus : ", {"bold": True, "color": ACCENT}),
      ("D3 du shield va sur A3, D11 sur D6, D13 sur D4. Repérer les deux extrémités par fonction, jamais par le nom de broche.", {})],
     size=10, color=BODY)

# ---------------------------------------------------------------- 6. H3 et H4
s = prs.slides.add_slide(BLANK)
header(s, "Harnais H3 et H4", "Moteurs — puissance et encodeur", 6)

text(s, Inches(0.7), Inches(1.55), Inches(5.8), Inches(0.3), "H3 — moteur gauche", size=13, color=INK, bold=True)
table(s, Inches(0.7), Inches(1.95), Inches(5.8),
      [["Fil", "Couleur", "Vers"],
       ["Moteur +", "Rouge", "Bornier shield A+"],
       ["Moteur −", "Noir", "Bornier shield A−"],
       ["Encodeur Vcc", "Bleu", "CN5-6 (+5 V)"],
       ["Encodeur GND", "Vert", "CN5-5 (GND)"],
       ["Encodeur A", "Jaune", "D3 (PD14, TIM1_CH1)"],
       ["Encodeur B", "Blanc", "D9 (PD15, TIM1_CH2)"]],
      [1.8, 1.3, 2.7], row_h=0.4, font_size=9.5)

text(s, Inches(6.75), Inches(1.55), Inches(5.8), Inches(0.3), "H4 — moteur droit", size=13, color=INK, bold=True)
table(s, Inches(6.75), Inches(1.95), Inches(5.8),
      [["Fil", "Couleur", "Vers"],
       ["Moteur +", "Rouge", "Bornier shield B+"],
       ["Moteur −", "Noir", "Bornier shield B−"],
       ["Encodeur Vcc", "Bleu", "CN5-15 (+5 V)"],
       ["Encodeur GND", "Vert", "CN5-16 (GND)"],
       ["Encodeur A", "Jaune", "CN5-14 (PA15, TIM2_CH1)"],
       ["Encodeur B", "Blanc", "CN7-6 (PB3, TIM2_CH2)"]],
      [1.8, 1.3, 2.7], row_h=0.4, font_size=9.5)

text(s, Inches(0.7), Inches(5.2), Inches(11.9), Inches(1.0),
     [("Encodeurs matériels : ", {"bold": True, "color": INK}),
      ("TIM1 (gauche, 16 bits) et TIM2 (droit, 32 bits), aucun décodage logiciel.   ", {}),
      ("La voie B droite arrive sur PB3, sur le Tag-Connect CN7 : brasure et SWO désactivé.", {"bold": True, "color": ACCENT})],
     size=10, color=BODY)

# ---------------------------------------------------------------- 7. options
s = prs.slides.add_slide(BLANK)
header(s, "Harnais H5 et H6", "Les deux options", 7)

text(s, Inches(0.7), Inches(1.75), Inches(5.9), Inches(0.3), "H5 — Mesure de tension batterie",
     size=14, color=INK, bold=True)
table(s, Inches(0.7), Inches(2.15), Inches(5.9),
      [["Fil", "Couleur", "Vers"],
       ["Point milieu 100k / 22k", "Violet", "A1 (PA2 / ADC1_IN7)"],
       ["Masse du diviseur", "Noir", "GND"]],
      [2.1, 1.3, 2.5], row_h=0.42, font_size=9.5)
text(s, Inches(0.7), Inches(3.6), Inches(5.9), Inches(1.0),
     "Rapport 0,180 : 14,4 V donne 2,60 V, 12 V donne 2,16 V, 10 V donne 1,80 V. Fuite 120 µA. "
     "Sans cette option, la carte ne surveille pas la batterie (FR-12 non couvert).",
     size=9.5, color=MUTED)

text(s, Inches(6.9), Inches(1.75), Inches(5.7), Inches(0.3), "H6 — IMU secondaire MPU-6050",
     size=14, color=INK, bold=True)
table(s, Inches(6.9), Inches(2.15), Inches(5.7),
      [["Fil", "Couleur", "Vers"],
       ["SDA", "Brun", "CN5-10 (PA10 / I2C1_SDA)"],
       ["SCL", "Rose", "CN5-7 (PB8 / I2C1_SCL)"]],
      [2.0, 1.3, 2.4], row_h=0.42, font_size=9.5)
text(s, Inches(6.9), Inches(3.6), Inches(5.7), Inches(1.0),
     "Attention : CN5 ne délivre que du +5 V, alors que le MPU-6050 exige 2,3 à 3,4 V. "
     "Prévoir un régulateur 3,3 V sur la plaquette. Usage : validation croisée, pas le fonctionnement nominal.",
     size=9.5, color=MUTED)

rect(s, Inches(0.7), Inches(4.75), Inches(11.9), Inches(1.5), fill=SOFT, line=LINE)
text(s, Inches(0.95), Inches(4.95), Inches(11.3), Inches(0.3),
     "Pourquoi ces deux options ne sont pas obligatoires", size=12, color=INK, bold=True)
text(s, Inches(0.95), Inches(5.35), Inches(11.3), Inches(0.8),
     "La carte MB1292B embarque déjà une IMU (ISM330DHCX sur I2C3) et le shield mesure déjà le courant. "
     "La tension batterie n'est en revanche pas mesurée nativement : H5 est la seule option qui apporte une fonction de sécurité.",
     size=10, color=BODY)

# ---------------------------------------------------------------- 8. CN5
s = prs.slides.add_slide(BLANK)
header(s, "Connecteur CN5", "STMod+ — encodeur droit et options", 8)

left = [["Pin", "MCU", "Usage"],
        ["5", "GND", "Masse encodeur H3"],
        ["6", "+5 V", "Vcc encodeur H3"],
        ["7", "PB8", "I2C1_SCL (option H6)"],
        ["10", "PA10", "I2C1_SDA (option H6)"],
        ["11", "PE3", "Libre"],
        ["13", "PA0", "Libre"]]
right = [["Pin", "MCU", "Usage"],
         ["14", "PA15", "Encodeur droit A (TIM2_CH1)"],
         ["15", "+5 V", "Vcc encodeur H4"],
         ["16", "GND", "Masse encodeur H4"],
         ["17", "PC11", "Libre"],
         ["18", "PC10", "Libre"],
         ["19", "PA5", "Libre"]]

table(s, Inches(0.7), Inches(1.8), Inches(5.85), left, [1.0, 1.5, 3.35], row_h=0.42, font_size=9.5)
table(s, Inches(6.75), Inches(1.8), Inches(5.85), right, [1.0, 1.5, 3.35], row_h=0.42, font_size=9.5)

rect(s, Inches(0.7), Inches(5.35), Inches(11.9), Inches(1.2), fill=SOFT, line=LINE)
text(s, Inches(0.95), Inches(5.5), Inches(11.3), Inches(0.9),
     [("La voie B de l'encodeur droit ne passe pas par CN5 : ", {"bold": True, "color": INK}),
      ("elle arrive sur PB3, uniquement disponible sur le footprint Tag-Connect CN7 (pas 1,27 mm). "
       "Brasure obligatoire, et la trace SWO est perdue.", {})],
     size=10, color=BODY)

# ---------------------------------------------------------------- 9. liste maîtresse
s = prs.slides.add_slide(BLANK)
header(s, "Récapitulatif", "Les 25 fils à préparer", 9)
rows = [["Harnais", "Fil", "Couleur", "Vers"]]
wires = [
    ("H1", "+12 V", "Rouge", "Bornier VIN"),
    ("H1", "0 V", "Noir", "Bornier GND"),
    ("H2", "S1 PWM gauche", "Gris", "D3 -> A3"),
    ("H2", "S2 PWM droit", "Gris", "D11 -> D6"),
    ("H2", "S3 DIR gauche", "Gris", "D12 -> D2"),
    ("H2", "S4 DIR droit", "Gris", "D13 -> D4"),
    ("H2", "S5 BRAKE gauche", "Gris", "D9 -> D8"),
    ("H2", "S6 BRAKE droit", "Gris", "D8 -> D7"),
    ("H2", "S7 CS gauche", "Gris", "A0 -> A2"),
    ("H2", "S8 CS droit", "Gris", "A1 -> A0"),
    ("H2", "+12 V", "Rouge", "VIN -> VIN"),
    ("H2", "+5 V", "Orange", "5V -> 5V"),
    ("H2", "GND", "Noir", "GND -> GND"),
    ("H3", "Moteur +", "Rouge", "Bornier A+"),
    ("H3", "Moteur −", "Noir", "Bornier A−"),
    ("H3", "Encodeur A", "Jaune", "D3 (TIM1_CH1)"),
    ("H3", "Encodeur B", "Blanc", "D9 (TIM1_CH2)"),
    ("H3", "Encodeur Vcc", "Bleu", "CN5-6"),
    ("H3", "Encodeur GND", "Vert", "CN5-5"),
    ("H4", "Moteur +", "Rouge", "Bornier B+"),
    ("H4", "Moteur −", "Noir", "Bornier B−"),
    ("H4", "Encodeur A", "Jaune", "CN5-14 (TIM2_CH1)"),
    ("H4", "Encodeur B", "Blanc", "CN7-6 (TIM2_CH2)"),
    ("H4", "Encodeur Vcc", "Bleu", "CN5-15"),
    ("H4", "Encodeur GND", "Vert", "CN5-16"),
]
for w in wires:
    rows.append(list(w))

shape = s.shapes.add_table(len(rows), 4, Inches(0.7), Inches(1.55), Inches(11.9),
                           Inches(0.28 + 0.205 * (len(rows) - 1)))
tbl = shape.table
tbl.first_row = False
tbl.horz_banding = False
for i, wd in enumerate([1.5, 3.4, 2.0, 5.0]):
    tbl.columns[i].width = Inches(wd)
for ri, row in enumerate(rows):
    tbl.rows[ri].height = Inches(0.28 if ri == 0 else 0.205)
    for ci, val in enumerate(row):
        c = tbl.cell(ri, ci)
        c.margin_left = Inches(0.07)
        c.margin_top = Inches(0.0)
        c.margin_bottom = Inches(0.0)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.fill.solid()
        c.fill.fore_color.rgb = INK if ri == 0 else (WHITE if ri % 2 else SOFT)
        p = c.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = str(val)
        r.font.name = FONT
        r.font.size = Pt(8.5)
        r.font.bold = ri == 0
        r.font.color.rgb = WHITE if ri == 0 else BODY

# ---------------------------------------------------------------- 10. mise sous tension
s = prs.slides.add_slide(BLANK)
header(s, "Avant de brancher", "Mise sous tension progressive", 10)
steps = [
    ("1", "Robot sur cales, roues libres", "Aucun essai libre tant que T-E-04 n'est pas passé."),
    ("2", "Batterie débranchée, JP2 sur ARDUINO", "Vérifier visuellement la position du cavalier."),
    ("3", "USB ST-LINK : énumération et version", "La console doit afficher la bannière de version."),
    ("4", "Vérifier les deux encodeurs à la main", "Les compteurs doivent bouger, dans le bon sens."),
    ("5", "Brancher la batterie, mesurer 12 à 14,4 V", "Vérifier 5 V et 3,3 V, aucun échauffement."),
    ("6", "Mode IDLE : moteurs inertes, frein serré", "Le robot ne doit pas bouger d'un millimètre."),
]
for i, (n, t, d) in enumerate(steps):
    y = Inches(1.75) + Inches(0.82) * i
    rect(s, Inches(0.7), y, Inches(0.42), Inches(0.42), fill=ACCENT, shape=MSO_SHAPE.OVAL)
    text(s, Inches(0.7), y + Inches(0.08), Inches(0.42), Inches(0.3), n, size=12, color=WHITE,
         bold=True, align=PP_ALIGN.CENTER)
    text(s, Inches(1.32), y + Inches(0.02), Inches(6.2), Inches(0.3), t, size=12, color=INK, bold=True)
    text(s, Inches(1.32), y + Inches(0.3), Inches(6.2), Inches(0.3), d, size=9.5, color=MUTED)

rect(s, Inches(7.9), Inches(1.75), Inches(4.7), Inches(4.6), fill=SOFT, line=LINE)
text(s, Inches(8.15), Inches(1.95), Inches(4.2), Inches(0.3), "Contrôles de continuité",
     size=12, color=INK, bold=True)
text(s, Inches(8.15), Inches(2.4), Inches(4.25), Inches(3.8),
     [("C1  Polarité du jack batterie", {"size": 9.5}),
      ("C2  Pas de court-circuit +12 V / GND", {"size": 9.5}),
      ("C3  Continuité de chaque fil, aux deux bouts", {"size": 9.5}),
      ("C4  Correspondance exacte des 11 fils de H2", {"size": 9.5}),
      ("C5  Continuité de la brasure PB3 sur CN7", {"size": 9.5}),
      ("C6  Les 6 fils de chaque moteur sont repérés", {"size": 9.5}),
      ("C7  Tension 5 V encodeur hors charge", {"size": 9.5}),
      ("C8  Tension 3,3 V carte", {"size": 9.5})],
     spacing=7)

# ---------------------------------------------------------------- 11. erreurs
s = prs.slides.add_slide(BLANK)
header(s, "Pièges", "Les trois erreurs qui coûtent cher", 11)
errs = [
    ("Ne jamais câbler de même nom à même nom", "Le shield D3 va sur A3, D11 sur D6, D13 sur D4. "
     "Sur la carte, D11/D12/D13 sont le bus SPI1 de l'écran : les brancher au hasard détruit l'affichage.", ACCENT),
    ("Le bleu est du 5 V", "L'encodeur est alimenté en 5 V car sa plage constructeur commence à 3,5 V. "
     "Envoyer ce 5 V sur une entrée analogique du MCU abîme le convertisseur.", ORANGE),
    ("PB3 est une brasure fragile", "La voie B de l'encodeur droit passe par le Tag-Connect CN7. "
     "Un faux contact ne provoque aucune erreur visible : TIM2 compte dans le vide. À contrôler avant chaque essai.", INK),
]
for i, (t, d, col) in enumerate(errs):
    y = Inches(1.8) + Inches(1.55) * i
    rect(s, Inches(0.7), y, Inches(11.9), Inches(1.3), fill=WHITE, line=LINE)
    rect(s, Inches(0.7), y, Inches(0.14), Inches(1.3), fill=col)
    text(s, Inches(1.05), y + Inches(0.18), Inches(10.9), Inches(0.35), t, size=15, color=INK, bold=True)
    text(s, Inches(1.05), y + Inches(0.58), Inches(11.0), Inches(0.6), d, size=10, color=MUTED)

# ---------------------------------------------------------------- 12. fin
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, fill=INK)
rect(s, 0, Inches(3.4), SW, Inches(0.06), fill=ACCENT)
text(s, Inches(0.9), Inches(2.55), Inches(11), Inches(0.7),
     "La référence reste la base de connaissances", size=30, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.7), Inches(11), Inches(1.2),
     [("Ce support est un aide-mémoire. En cas de doute, les documents 03 (interconnexions) et 06 (couleurs) font foi.",
       {"size": 14, "color": RGBColor(0xCB, 0xD5, 0xE1)}),
      ("Toute modification de câblage se fait d'abord dans 03-boards-interfaces.md, puis ici.",
       {"size": 14, "color": RGBColor(0xCB, 0xD5, 0xE1)})],
     spacing=14)
text(s, Inches(0.9), Inches(6.4), Inches(8), Inches(0.4),
     "Robot pendule inversé — dossier documentaire 01 à 11", size=11, color=RGBColor(0x64, 0x74, 0x8B))

prs.core_properties.title = "Câblage du robot pendule"
prs.core_properties.subject = "Aide-mémoire de câblage — robot pendule inversé à deux roues"
prs.core_properties.author = "Chef de projet"
prs.save(OUT)
print("OK", OUT, "slides:", len(prs.slides))
