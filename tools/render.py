#!/usr/bin/env python3
"""Renderer for The Sunday Record — one-image front page of Sunday 29 Nov 2026.
Reads the hand-kept wire copy in wirecopy.py, counts what it prints from that
same copy, and draws entry.png at 1024x1024 with PIL."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wirecopy as wc

W = H = 1024
PAPER = (247, 243, 233)
INK = (18, 20, 24)
FAINT = (90, 92, 96)
ACCENT = (163, 22, 33)
RULE = (18, 20, 24)
CHIP = {
    "NEW": (22, 110, 60),
    "DEVELOPING": (176, 110, 10),
    "CLAIM": (163, 22, 33),
}
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def audit():
    items = wc.COPY
    zones = sorted({s["zone"] for s in items})
    beats = sorted({s["beat"] for s in items})
    wires = sorted({s["wire"] for s in items})
    return {
        "total": len(items),
        "fresh": sum(1 for s in items if s["mark"] == "NEW"),
        "dev": sum(1 for s in items if s["mark"] == "DEVELOPING"),
        "claim": sum(1 for s in items if s["mark"] == "CLAIM"),
        "zones": len(zones),
        "beats": len(beats),
        "wires": len(wires),
        "wire_names": wires,
    }


def story_block(draw, s, x, y, width, lead=False):
    """Draw one story; return height used."""
    hf = F(SERIF_B, 23 if lead else 13)
    df = F(SANS, 12 if lead else 10)
    meta = F(SANS_B, 8)
    hed_step = 28 if lead else 15
    dek_step = 15 if lead else 11
    hlines = wrap(draw, s["hed"], hf, width)
    for ln in hlines:
        draw.text((x, y), ln, font=hf, fill=INK)
        y += hed_step
    dlines = wrap(draw, s["dek"], df, width)
    for ln in dlines:
        draw.text((x, y), ln, font=df, fill=(40, 42, 46))
        y += dek_step
    tag = s["wire"].upper()
    col = CHIP[s["mark"]]
    draw.text((x, y + 1), tag, font=meta, fill=FAINT)
    tw = draw.textlength(tag, font=meta)
    cx = x + tw + 6
    label = s["mark"]
    lw = draw.textlength(label, font=meta)
    draw.rectangle([cx, y, cx + lw + 8, y + 11], outline=col, width=1)
    draw.text((cx + 4, y + 1), label, font=meta, fill=col)
    y += 11  # meta line: source tag + status chip
    draw.line([x, y + 2, x + width, y + 2], fill=(178, 172, 158), width=1)
    return y + 4  # breathing room under the rule


def panel(draw, x, y, width, title, lines, tf_size=12, lf_size=9):
    tf = F(SANS_B, tf_size)
    lf = F(SANS, lf_size)
    body = []
    for ln in lines:
        body.extend(wrap(draw, ln, lf, width - 16))
    h = 22 + len(body) * 11 + 6
    draw.rectangle([x, y, x + width, y + h], outline=RULE, width=2)
    draw.rectangle([x, y, x + width, y + 20], fill=INK)
    draw.text((x + 8, y + 4), title, font=tf, fill=PAPER)
    yy = y + 24
    for ln in body:
        draw.text((x + 8, yy), ln, font=lf, fill=INK)
        yy += 11
    return h


def main():
    a = audit()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 26  # margin
    # --- masthead ---
    d.line([M, 14, W - M, 14], fill=RULE, width=3)
    name = F(SERIF_B, 52)
    title = "THE SUNDAY RECORD"
    tw = d.textlength(title, font=name)
    d.text(((W - tw) / 2, 16), title, font=name, fill=INK)
    sub = F(SANS_B, 12)
    left = "SUNDAY 29 NOVEMBER 2026"
    right = ("{total} STORIES · {fresh} FIRST REPORTS · {dev} DEVELOPING · "
             "{zones} REGIONS · {beats} DESKS · {wires} SOURCES").format(**a)
    d.text((M, 84), left, font=sub, fill=ACCENT)
    rw = d.textlength(right, font=sub)
    d.text((W - M - rw, 84), right, font=sub, fill=INK)
    d.line([M, 104, W - M, 104], fill=RULE, width=2)
    d.line([M, 108, W - M, 108], fill=RULE, width=1)

    top = 116
    col_w = 234
    gap = 14
    col_x = [21 + i * (col_w + gap) for i in range(4)]
    bottom = 972

    items = wc.COPY
    lead, rest = items[0], items[1:]

    # lead spans columns 1-2
    lead_w = col_w * 2 + gap
    y_lead_end = story_block(d, lead, col_x[0], top, lead_w, lead=True)

    # right column: date check + markets panels
    rx = col_x[3]
    ry = top
    tossed = ["TOSSED {0}: {1}".format(t["mark"], t["hed"]) for t in wc.TOSSED]
    dc_lines = ["KEPT {0} of {1} checked items: {2} first reports, {3} "
                "developing, {4} single-source claim.".format(
                    a["total"], a["total"] + len(wc.TOSSED),
                    a["fresh"], a["dev"], a["claim"])] + tossed
    ry += panel(d, rx, ry, col_w, "DATE CHECK — 29 NOV ONLY", dc_lines) + 10
    ry += panel(d, rx, ry, col_w, "MARKETS — SUNDAY", wc.MARKETS) + 10
    rail_end = ry

    # flow the rest: columns 1-2 start under the lead; column 4 under panels
    heights = [y_lead_end, y_lead_end, top, rail_end]
    order = sorted(range(len(rest)), key=lambda i: 0)
    for i in order:
        s = rest[i]
        # measure on a scratch draw
        scratch = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        # estimate the block height by replicating the wrap counts
        hf = F(SERIF_B, 13)
        df = F(SANS, 10)
        est = (len(wrap(scratch, s["hed"], hf, col_w)) * 15
               + len(wrap(scratch, s["dek"], df, col_w)) * 11 + 16)
        c = min(range(4), key=lambda k: heights[k])
        if heights[c] + est > bottom:
            c = min((k for k in range(4) if heights[k] + est <= bottom),
                    key=lambda k: heights[k], default=None)
            if c is None:
                raise SystemExit("layout overflow at: " + s["hed"])
        heights[c] = story_block(d, s, col_x[c], heights[c], col_w)

    # --- footer ---
    d.line([M, 974, W - M, 974], fill=RULE, width=2)
    ff = F(SANS, 9)
    src_line = "SOURCES: " + " · ".join(a["wire_names"])
    for j, ln in enumerate(wrap(d, src_line, ff, W - 2 * M)):
        d.text((M, 980 + j * 11), ln, font=ff, fill=FAINT)
    note = ("Every story above was first reported on Sunday 29 November 2026 "
            "in some time zone, or is labelled with its status. Compiled from "
            "wire and public reports; figures as reported by the named source.")
    nf = F(SANS, 9)
    d.text((M, 1004), note, font=nf, fill=FAINT)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                       "entry.png")
    img.save(out, optimize=True)
    print("audit:", a)
    print("wrote", os.path.normpath(out), os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
