#!/usr/bin/env python3
"""
Chessnut Move — COMPUTEX BC Award 决赛演示 PPT
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Colors
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
DARK_GRAY = RGBColor(0x2D, 0x2D, 0x2D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xC8, 0x96, 0x2E)  # Gold/chess gold
LIGHT_GRAY = RGBColor(0x8A, 0x8A, 0x8A)
RED_ACCENT = RGBColor(0xD4, 0x3D, 0x3D)
GREEN = RGBColor(0x46, 0xD1, 0x60)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

W = prs.slide_width
H = prs.slide_height


def add_bg(slide, color=BLACK):
    """Set solid background color"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT, font_name="Calibri"):
    """Add a textbox with text"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_multiline_textbox(slide, left, top, width, height, lines, default_size=18, default_color=WHITE):
    """Add a textbox with multiple lines, each can have different formatting"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    
    for i, line_data in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        
        text = line_data.get("text", "")
        p.text = text
        p.font.size = Pt(line_data.get("size", default_size))
        p.font.color.rgb = line_data.get("color", default_color)
        p.font.bold = line_data.get("bold", False)
        p.font.name = line_data.get("font", "Calibri")
        p.alignment = line_data.get("align", PP_ALIGN.LEFT)
        p.space_after = Pt(line_data.get("space_after", 6))
        p.space_before = Pt(line_data.get("space_before", 0))
    
    return txBox


def add_rounded_rect(slide, left, top, width, height, fill_color, text="", font_size=14, text_color=WHITE):
    """Add a rounded rectangle with optional text"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    
    if text:
        tf = shape.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.color.rgb = text_color
        p.font.name = "Calibri"
        tf.paragraphs[0].space_before = Pt(0)
        tf.paragraphs[0].space_after = Pt(0)
    
    return shape


def add_line(slide, left, top, width, color=ACCENT, thickness=Pt(2)):
    """Add a horizontal line"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, thickness
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


# ============================================================
# SLIDE 1 — TITLE
# ============================================================
slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
add_bg(slide1, BLACK)

# Gold line at top
add_line(slide1, Inches(1.5), Inches(1.8), Inches(3), ACCENT)

# Product name
add_textbox(slide1, Inches(1.5), Inches(2.0), Inches(10), Inches(1.2),
    "CHESSNUT MOVE", font_size=52, color=WHITE, bold=True)

# Tagline
add_textbox(slide1, Inches(1.5), Inches(3.2), Inches(10), Inches(0.8),
    "The World's First Simultaneous-Movement Robotic Chessboard",
    font_size=24, color=ACCENT, bold=False)

# Subtitle
add_textbox(slide1, Inches(1.5), Inches(4.3), Inches(10), Inches(0.6),
    "Where Tradition Moves Forward",
    font_size=20, color=LIGHT_GRAY, bold=False)

# Bottom info
add_textbox(slide1, Inches(1.5), Inches(6.0), Inches(5), Inches(0.5),
    "COMPUTEX 2026  ·  Best Choice Award Finalist",
    font_size=14, color=LIGHT_GRAY)

add_textbox(slide1, Inches(8.5), Inches(6.0), Inches(3.5), Inches(0.5),
    "chessnutech.com",
    font_size=14, color=LIGHT_GRAY, alignment=PP_ALIGN.RIGHT)


# ============================================================
# SLIDE 2 — THE PROBLEM
# ============================================================
slide2 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide2, BLACK)

# Title
add_textbox(slide2, Inches(1.5), Inches(0.6), Inches(10), Inches(0.8),
    "Chess Players Deserve Better",
    font_size=36, color=WHITE, bold=True)

add_line(slide2, Inches(1.5), Inches(1.5), Inches(2.5), ACCENT)

# Three problem boxes
problems = [
    {
        "icon": "📱",
        "title": "Digital Chess Lost the Soul",
        "desc": "Playing on a screen loses the tactile\nsatisfaction of moving real pieces."
    },
    {
        "icon": "🪵",
        "title": "Traditional Boards Are Dumb",
        "desc": "No AI, no online play, no analysis —\njust wood and plastic."
    },
    {
        "icon": "🤖",
        "title": "Smart Boards Were Slow & Ugly",
        "desc": "Robotic arms move pieces one by one.\nIndustrial design on your coffee table."
    },
]

for i, prob in enumerate(problems):
    x = Inches(1.5 + i * 3.5)
    y = Inches(2.2)
    
    # Box background
    add_rounded_rect(slide2, x, y, Inches(3.0), Inches(3.2), DARK_GRAY)
    
    # Emoji
    add_textbox(slide2, x, Inches(2.4), Inches(3.0), Inches(0.8),
        prob["icon"], font_size=40, alignment=PP_ALIGN.CENTER)
    
    # Title
    add_textbox(slide2, x + Inches(0.2), Inches(3.2), Inches(2.6), Inches(0.6),
        prob["title"], font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    
    # Description
    add_textbox(slide2, x + Inches(0.2), Inches(3.9), Inches(2.6), Inches(1.2),
        prob["desc"], font_size=13, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)


# Bottom stat
add_textbox(slide2, Inches(1.5), Inches(6.0), Inches(10), Inches(0.5),
    "600M+ chess players worldwide  ·  200M+ on online platforms  ·  None had a board that felt alive",
    font_size=15, color=ACCENT, alignment=PP_ALIGN.LEFT)


# ============================================================
# SLIDE 3 — THE SOLUTION
# ============================================================
slide3 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide3, BLACK)

# Title
add_textbox(slide3, Inches(1.5), Inches(0.6), Inches(10), Inches(0.8),
    "The Chessboard That Feels Alive",
    font_size=36, color=WHITE, bold=True)

add_line(slide3, Inches(1.5), Inches(1.5), Inches(2.5), ACCENT)

# Three value propositions
values = [
    {
        "num": "01",
        "title": "All Pieces Move Simultaneously",
        "desc": "Reset in 3 seconds, not 30.\nMagnetic drive — no robotic arm."
    },
    {
        "num": "02",
        "title": "1mm Precision Recognition",
        "desc": "Every piece, every position.\nFull-board accuracy, zero errors."
    },
    {
        "num": "03",
        "title": "Video Integration",
        "desc": "Replay grandmaster games\non a real physical board."
    },
]

for i, val in enumerate(values):
    x = Inches(1.5 + i * 3.5)
    y = Inches(2.2)
    
    # Number
    add_textbox(slide3, x, y, Inches(3.0), Inches(0.6),
        val["num"], font_size=48, color=ACCENT, bold=True)
    
    # Title
    add_textbox(slide3, x, Inches(3.0), Inches(3.0), Inches(0.6),
        val["title"], font_size=18, color=WHITE, bold=True)
    
    # Description
    add_textbox(slide3, x, Inches(3.7), Inches(3.0), Inches(1.2),
        val["desc"], font_size=14, color=LIGHT_GRAY)


# Bottom competitive comparison
add_textbox(slide3, Inches(1.5), Inches(5.5), Inches(10), Inches(0.8),
    "vs. SenseRobot (only competitor): Sequential arm movement  ·  Grid-based recognition  ·  No video integration",
    font_size=12, color=LIGHT_GRAY)

add_textbox(slide3, Inches(1.5), Inches(6.2), Inches(10), Inches(0.5),
    "⬛  Simultaneous    ⬛  1mm Precision    ⬛  Video Replay    ⬛  0.1s Response    ⬛  Voice Control",
    font_size=13, color=ACCENT)


# ============================================================
# SLIDE 4 — TECHNOLOGY DEEP DIVE
# ============================================================
slide4 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide4, BLACK)

# Title
add_textbox(slide4, Inches(1.5), Inches(0.5), Inches(10), Inches(0.7),
    "Three Breakthroughs",
    font_size=36, color=WHITE, bold=True)

add_line(slide4, Inches(1.5), Inches(1.3), Inches(2.5), ACCENT)

# Three columns
tech_columns = [
    {
        "title": "Simultaneous\nMovement",
        "points": [
            "Magnetic drive system",
            "No exposed mechanical arm",
            "32 pieces move at once",
            "Average move time < 3 sec",
            "10Hz refresh rate",
            "0.1s response time",
        ]
    },
    {
        "title": "Full-Board\nRecognition",
        "points": [
            "Unique RFID chip per piece",
            "1mm position accuracy",
            "Not grid — real coordinates",
            "Detect boundary touching",
            "Handle any setup",
            "Zero error tracking",
        ]
    },
    {
        "title": "Video\nIntegration",
        "points": [
            "Import from any chess video",
            "Auto-replay grandmaster games",
            "Endgame training",
            "Zero setup time",
            "PGN file support",
            "Immersive physical replay",
        ]
    },
]

for i, col in enumerate(tech_columns):
    x = Inches(1.5 + i * 3.5)
    y = Inches(1.8)
    
    # Column box
    add_rounded_rect(slide4, x, y, Inches(3.0), Inches(4.8), DARK_GRAY)
    
    # Column title
    add_textbox(slide4, x + Inches(0.2), Inches(2.0), Inches(2.6), Inches(0.9),
        col["title"], font_size=20, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
    
    # Bullet points
    for j, point in enumerate(col["points"]):
        add_textbox(slide4, x + Inches(0.3), Inches(3.1 + j * 0.42), Inches(2.4), Inches(0.4),
            f"→  {point}", font_size=12, color=WHITE)


# ============================================================
# SLIDE 5 — LIVE DEMO
# ============================================================
slide5 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide5, BLACK)

# Big centered text
add_textbox(slide5, Inches(1), Inches(1.5), Inches(11.3), Inches(1.2),
    "LIVE DEMO", font_size=72, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

add_line(slide5, Inches(5), Inches(3.0), Inches(3.3), ACCENT)

# Demo items
demos = [
    "🌐   Online Play — Live game, real-time piece movement",
    "📹   Video Replay — Kasparov vs Deep Blue, physical board",
    "🗣️   Voice Control — \"New game\" — 32 pieces, 3 seconds",
]

for i, demo in enumerate(demos):
    add_textbox(slide5, Inches(3.5), Inches(3.5 + i * 0.7), Inches(6.5), Inches(0.5),
        demo, font_size=18, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)


# ============================================================
# SLIDE 6 — MARKET & RESULTS
# ============================================================
slide6 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide6, BLACK)

# Title
add_textbox(slide6, Inches(1.5), Inches(0.5), Inches(10), Inches(0.7),
    "Not a Prototype. A Business.",
    font_size=36, color=WHITE, bold=True)

add_line(slide6, Inches(1.5), Inches(1.3), Inches(2.5), ACCENT)

# Left column — Market
add_textbox(slide6, Inches(1.5), Inches(1.8), Inches(5), Inches(0.5),
    "MARKET", font_size=16, color=ACCENT, bold=True)

market_data = [
    ("$3.2B", "Global chess market (2025)"),
    ("$180M", "Smart board segment, growing 15%+ YoY"),
    ("600M+", "Chess players worldwide"),
    ("200M+", "Active online platform users"),
]

for i, (num, desc) in enumerate(market_data):
    add_textbox(slide6, Inches(1.5), Inches(2.5 + i * 0.7), Inches(1.5), Inches(0.5),
        num, font_size=22, color=ACCENT, bold=True)
    add_textbox(slide6, Inches(3.2), Inches(2.5 + i * 0.7), Inches(4), Inches(0.5),
        desc, font_size=14, color=WHITE)

# Right column — Results
add_textbox(slide6, Inches(7.5), Inches(1.8), Inches(5), Inches(0.5),
    "TRACTION", font_size=16, color=ACCENT, bold=True)

results = [
    "✅  Shipping today — not a concept",
    "✅  Amazon US + EU in stock",
    "✅  4.2+ star rating",
    "✅  100,000+ Chessnut ecosystem users",
    "✅  US & EU warehouse fulfillment",
]

for i, r in enumerate(results):
    add_textbox(slide6, Inches(7.5), Inches(2.5 + i * 0.55), Inches(5), Inches(0.5),
        r, font_size=14, color=WHITE)

# Pricing
add_rounded_rect(slide6, Inches(7.5), Inches(5.5), Inches(4.5), Inches(0.8), DARK_GRAY,
    "Plastic Set $899  ·  Wooden Set $1,099", font_size=16, text_color=ACCENT)

# Closing statement
add_line(slide6, Inches(1.5), Inches(6.3), Inches(10.3), ACCENT, Pt(1))

add_textbox(slide6, Inches(1.5), Inches(6.4), Inches(10.3), Inches(0.6),
    "Chessnut Move — Where Tradition Moves Forward",
    font_size=22, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)


# ============================================================
# SAVE
# ============================================================
output_path = "/root/.openclaw/workspace/Chessnut_Move_COMPUTEX_BC_Award_2026.pptx"
prs.save(output_path)
print(f"✅ PPT saved to {output_path}")
