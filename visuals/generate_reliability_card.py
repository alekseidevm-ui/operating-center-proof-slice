#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "visuals" / "reliability_case_card.png"
FLOW_OUT = ROOT / "visuals" / "reliability_control_flow.png"
W, H = 1600, 1000


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    names = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], value: str, size: int, color: str, bold: bool = False) -> None:
    draw.text(xy, value, font=font(size, bold), fill=color)


def pill(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, fill: str, color: str) -> None:
    draw.rounded_rectangle(box, radius=24, fill=fill)
    bbox = draw.textbbox((0, 0), label, font=font(24, True))
    x = box[0] + (box[2] - box[0] - (bbox[2] - bbox[0])) // 2
    y = box[1] + (box[3] - box[1] - (bbox[3] - bbox[1])) // 2 - 2
    text(draw, (x, y), label, 24, color, True)


img = Image.new("RGB", (W, H), "#08111f")
draw = ImageDraw.Draw(img)

text(draw, (90, 70), "AI WORKFLOW RELIABILITY", 30, "#62d3ff", True)
text(draw, (90, 118), "HTTP 200 did not mean the CRM record existed", 54, "#f4f7fb", True)
text(draw, (90, 192), "A replayable six-scenario reference case", 28, "#a9b7ca")

left = (90, 285, 755, 825)
right = (845, 285, 1510, 825)
draw.rounded_rectangle(left, radius=28, fill="#171d2b", outline="#f26370", width=3)
draw.rounded_rectangle(right, radius=28, fill="#11251f", outline="#43d49b", width=3)

pill(draw, (135, 325, 300, 382), "BEFORE", "#52232b", "#ff9aa3")
text(draw, (135, 425), "Status-code-only", 34, "#f4f7fb", True)
text(draw, (135, 474), "workflow", 34, "#f4f7fb", True)
text(draw, (135, 565), "2", 82, "#ff7b87", True)
text(draw, (225, 590), "false successes", 30, "#f4f7fb", True)
text(draw, (135, 690), "1 duplicate execution", 26, "#c8d1dd")
text(draw, (135, 735), "1 approval bypass", 26, "#c8d1dd")

pill(draw, (890, 325, 1035, 382), "AFTER", "#174838", "#83efbd")
text(draw, (890, 425), "Receipt validation", 34, "#f4f7fb", True)
text(draw, (890, 474), "+ controlled failure paths", 30, "#f4f7fb", True)
text(draw, (890, 565), "0", 82, "#63e6ad", True)
text(draw, (980, 590), "false successes", 30, "#f4f7fb", True)
text(draw, (890, 680), "1 recovered by retry", 26, "#c8d1dd")
text(draw, (890, 725), "2 sent to dead-letter", 26, "#c8d1dd")
text(draw, (890, 770), "duplicate skipped • approval blocked", 24, "#c8d1dd")

draw.line((755, 555, 845, 555), fill="#62d3ff", width=5)
draw.polygon([(845, 555), (820, 541), (820, 569)], fill="#62d3ff")

text(draw, (90, 890), "Evidence: 6 synthetic fixtures • 7 automated tests • before/after audit logs", 26, "#b9c6d7")
text(draw, (90, 932), "Reference implementation — no client or production claim", 22, "#73839a")

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, "PNG", optimize=True)

flow = Image.new("RGB", (W, H), "#08111f")
fd = ImageDraw.Draw(flow)
text(fd, (90, 70), "CONTROL FLOW", 30, "#62d3ff", True)
text(fd, (90, 118), "A green API response is not the business result", 52, "#f4f7fb", True)


def node(x: int, y: int, width: int, label: str, fill: str, outline: str) -> None:
    fd.rounded_rectangle((x, y, x + width, y + 92), radius=20, fill=fill, outline=outline, width=3)
    bbox = fd.textbbox((0, 0), label, font=font(24, True))
    tx = x + (width - (bbox[2] - bbox[0])) // 2
    ty = y + (92 - (bbox[3] - bbox[1])) // 2 - 4
    text(fd, (tx, ty), label, 24, "#f4f7fb", True)


def arrow(x1: int, y: int, x2: int, color: str = "#62d3ff") -> None:
    fd.line((x1, y, x2, y), fill=color, width=4)
    fd.polygon([(x2, y), (x2 - 18, y - 10), (x2 - 18, y + 10)], fill=color)


text(fd, (90, 245), "BEFORE", 26, "#ff9aa3", True)
node(90, 290, 250, "Trigger", "#171d2b", "#5f6c80")
node(470, 290, 270, "Connector", "#171d2b", "#5f6c80")
node(870, 290, 270, "HTTP 2xx?", "#52232b", "#f26370")
node(1270, 290, 240, "Completed", "#52232b", "#f26370")
arrow(340, 336, 470)
arrow(740, 336, 870)
arrow(1140, 336, 1270, "#f26370")
text(fd, (870, 405), "Missing record_id is never checked", 23, "#ff9aa3")

text(fd, (90, 525), "AFTER", 26, "#83efbd", True)
node(90, 570, 230, "Approval", "#11251f", "#43d49b")
node(390, 570, 250, "Idempotency", "#11251f", "#43d49b")
node(710, 570, 230, "Connector", "#11251f", "#43d49b")
node(1010, 570, 290, "Validate receipt", "#174838", "#43d49b")
node(1370, 570, 140, "Done", "#174838", "#43d49b")
arrow(320, 616, 390)
arrow(640, 616, 710)
arrow(940, 616, 1010)
arrow(1300, 616, 1370, "#43d49b")

fd.line((1155, 662, 1155, 755), fill="#ffb45e", width=4)
fd.polygon([(1155, 755), (1145, 737), (1165, 737)], fill="#ffb45e")
node(930, 755, 450, "Retry → dead-letter → alert", "#352819", "#ffb45e")
text(fd, (90, 890), "Every decision writes an audit event. Persistent failure remains visible.", 28, "#b9c6d7")
text(fd, (90, 932), "Synthetic reference pattern for n8n, Claude and API workflows", 22, "#73839a")

flow.save(FLOW_OUT, "PNG", optimize=True)
print(OUT)
print(FLOW_OUT)
