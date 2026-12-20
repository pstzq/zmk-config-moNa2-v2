#!/usr/bin/env python3
"""
moNa2 Layer & Trackball Behavior SVG Generator.

Reads mona2.keymap and mona2_r.overlay; outputs keymap-drawer/mona2_behavior.svg.
Invoked by .github/workflows/draw.yml on every keymap push.
"""
import re
from pathlib import Path

ROOT    = Path(__file__).parent.parent
KEYMAP  = ROOT / "config" / "mona2.keymap"
OVERLAY = ROOT / "boards" / "shields" / "mona2" / "mona2_r.overlay"
OUTPUT  = ROOT / "keymap-drawer" / "mona2_behavior.svg"

# ── Parse source files ──────────────────────────────────────────────────────────

def parse_display_names(text):
    """レイヤーの display-name を順に返す。

    注意: 走査範囲を `zmk,keymap` ノード以降に限定している。2026-08-12 の
    runtime-combo 移行でコンボ側にも display-name が付いたため、ファイル全体を
    見ると 8 個のコンボ名が先頭にレイヤーとして混ざり、以降の層番号が全て +8
    ずれる（Tab がレイヤー0・★デフォルト層として描かれていた）。
    """
    m = re.search(r'compatible\s*=\s*"zmk,keymap"', text)
    scope = text[m.end():] if m else text
    return re.findall(r'display-name\s*=\s*"([^"]+)"', scope)

def _subnode_layers(text, node):
    m = re.search(node + r"\s*\{[^}]*layers\s*=\s*<([^>]+)>", text, re.DOTALL)
    return set(map(int, m.group(1).split())) if m else set()

def _xy_scale(text):
    """precision サブノードの `zip_xy_scaler <m> <d>` を "1/3" の形で返す。"""
    m = re.search(r"precision\s*\{.*?zip_xy_scaler\s+(\d+)\s+(\d+)", text, re.DOTALL)
    return f"{m.group(1)}/{m.group(2)}" if m else None

def parse_overlay(text):
    m = re.search(r"zip_temp_layer\s+(\d+)", text)
    aml     = int(m.group(1)) if m else None
    scroll  = _subnode_layers(text, "scroller")
    pan     = _subnode_layers(text, "panner")
    gesture = _subnode_layers(text, "gesturer_mac") | _subnode_layers(text, "gesturer_win")
    keybind = _subnode_layers(text, "cursor_keys")
    precise = _subnode_layers(text, "precision")
    return aml, scroll, pan, gesture, keybind, precise, _xy_scale(text)

# ── Static layer descriptions (keyed by display-name) ──────────────────────────

# Colors harmonized with keymap-drawer GitHub palette
LAYER_COLOR = {
    "MAC":    "#58a6ff",
    "WIN":    "#58a6ff",
    "O24":    "#bc8cff",
    "SYM":    "#3fb950",
    "NUM":    "#3fb950",
    "NAV-W":  "#f0883e",
    "NAV-M":  "#f0883e",
    "BLE":    "#f85149",
    "PAN":    "#39c5cf",
    "SNAP-M": "#db61a2",
    "SNAP-W": "#db61a2",
    "CLICK":   "#bc8cff",
    "PRECISE": "#bc8cff",
}

ACTIVATION = {
    "MAC":    "BT0 · BT4  /  USB(macOS·iOS)  自動",
    "WIN":    "BT1〜3  /  USB(Win)  自動  /  BLE層の W",
    "O24":    "Q + P 同時押し（トグル）",
    "SYM":    "Space 長押し",
    "NUM":    "Enter 長押し",
    "NAV-W":  "英数 or かな 長押し  (WIN ベース時)",
    "NAV-M":  "英数 or かな 長押し  (MAC ベース時)",
    "BLE":    "英数 ＆ かな  同時押し (コンボ)",
    "PAN":    "P 長押し",
    "SNAP-M": "Q 長押し  (MAC ベース時)",
    "SNAP-W": "Q 長押し  (WIN ベース時)",
    "CLICK":   "ボール操作で自動  /  Del 等 長押し",
    "PRECISE": "F 長押し（400ms）",
}

# (background, foreground, label)  — pastel fills consistent with keymap-drawer combo/held colors
BALL_CURSOR  = ("#16263a", "#58a6ff", "カーソル")
BALL_AUTO    = ("#14281a", "#3fb950", "→ 自動で CLICK へ")
BALL_SCROLL  = ("#14281a", "#3fb950", "スクロール")
BALL_BUTTONS = ("#261a38", "#bc8cff", "左右クリック・戻る/進む・C=パン")
BALL_VOLUME  = ("#2e2612", "#d29922", "ボリューム（エンコーダ共通）")
BALL_PAN     = ("#10292c", "#39c5cf", "2D パン（自由スクロール）")
BALL_GESTURE = ("#2e1d10", "#f0883e", "ジェスチャー（ウィンドウスナップ）")
BALL_KEYBIND = ("#16263a", "#58a6ff", "矢印キー入力")
BALL_PRECISE = ("#16263a", "#58a6ff", "カーソル（{} 速）")

# ── Design tokens (aligned with keymap-drawer) ──────────────────────────────────

FONT     = '-apple-system, "Segoe UI", "Hiragino Sans", "Noto Sans JP", Roboto, sans-serif'
# DYA Studio 風のダークテーマ (2026-12)
C_BG     = "#1e1e1e"
C_BG_ALT = "#252525"
C_BORDER = "#3d3d3d"
C_TEXT   = "#e8e8e8"
C_MUTED  = "#9a9a9a"

W       = 788
ROW_H   = 44
TITLE_H = 36
HEAD_H  = 30
PAD     = 12

# column x positions and widths (must sum to W)
CX = [0,   52,  170, 450]
CW = [52,  118, 280, 338]

# ── SVG primitives ──────────────────────────────────────────────────────────────

def rect(x, y, w, h, fill, rx=None, stroke=None, stroke_width=None):
    s  = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
    s += f' rx="{rx}"' if rx else ""
    s += f' stroke="{stroke}" stroke-width="{stroke_width}"' if stroke else ""
    return s + "/>"

def text(x, y, txt, anchor="start", size=13, bold=False, fill=C_TEXT):
    fw = "bold" if bold else "normal"
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"'
            f" font-family='{FONT}'"
            f' font-weight="{fw}" fill="{fill}">{txt}</text>')

def line(x1, y1, x2, y2, color=C_BORDER, width=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'

def pill(cx, cy, label, bg, fg, min_w=90):
    pw = max(int(sum(11 if ord(ch) > 0x2000 else 6.5 for ch in label)) + 24, min_w)
    ph = 22
    px, py = cx - pw // 2, cy - ph // 2
    return (rect(px, py, pw, ph, bg, rx=11)
            + text(cx, cy + 4, label, anchor="middle", size=11, bold=True, fill=fg))

# ── Main SVG builder ────────────────────────────────────────────────────────────

def build(display_names, aml, scroll_layers, pan_layers, gesture_layers, keybind_layers,
          precise_layers, xy_scale):
    n = len(display_names)
    H = TITLE_H + HEAD_H + n * ROW_H + PAD + 14

    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')

    # background
    out.append(rect(0, 0, W, H, C_BG, rx=10))

    # title
    out.append(text(PAD, TITLE_H // 2 + 6,
                    "moNa2 — 各レイヤーとトラックボールの動き",
                    anchor="start", size=14, bold=True, fill=C_TEXT))
    out.append(line(0, TITLE_H, W, TITLE_H))

    # header row
    hy = TITLE_H
    out.append(rect(0, hy, W, HEAD_H, C_BG_ALT))
    for col_x, col_w, label in [
        (CX[0], CW[0], "#"),
        (CX[1], CW[1], "レイヤー"),
        (CX[2], CW[2], "入り方"),
        (CX[3], CW[3], "トラックボール"),
    ]:
        center = label in ("#", "トラックボール")
        tx     = col_x + (col_w // 2 if center else 8)
        out.append(text(tx, hy + HEAD_H // 2 + 5, label,
                        anchor="middle" if center else "start",
                        size=11, bold=True, fill=C_MUTED))
    out.append(line(0, hy + HEAD_H, W, hy + HEAD_H))

    # data rows
    for i, name in enumerate(display_names):
        ry = TITLE_H + HEAD_H + i * ROW_H
        cy = ry + ROW_H // 2
        bg = C_BG if i % 2 == 0 else C_BG_ALT
        out.append(rect(0, ry, W, ROW_H, bg))
        out.append(line(0, ry + ROW_H, W, ry + ROW_H))

        color = LAYER_COLOR.get(name, C_MUTED)

        # col 0: index badge
        bx = CX[0] + CW[0] // 2
        out.append(rect(bx - 14, cy - 13, 28, 26, color, rx=4))
        out.append(text(bx, cy + 5, str(i), anchor="middle", size=12, bold=True, fill="#111111"))

        # col 1: layer name
        star = " ★" if i == 0 else ""
        out.append(text(CX[1] + 8, cy + 5, name + star, size=12, bold=True, fill=color))

        # col 2: activation
        act = ACTIVATION.get(name, "—")
        out.append(text(CX[2] + 10, cy + 5, act, size=11, fill=C_TEXT))

        # col 3: trackball behavior
        ball_cx = CX[3] + CW[3] // 2
        if i in scroll_layers:
            out.append(pill(ball_cx, cy, BALL_SCROLL[2], BALL_SCROLL[0], BALL_SCROLL[1]))
        elif i in pan_layers:
            out.append(pill(ball_cx, cy, BALL_PAN[2], BALL_PAN[0], BALL_PAN[1], min_w=CW[3] - 20))
        elif i in gesture_layers:
            out.append(pill(ball_cx, cy, BALL_GESTURE[2], BALL_GESTURE[0], BALL_GESTURE[1], min_w=CW[3] - 20))
        elif i in keybind_layers:
            out.append(pill(ball_cx, cy, BALL_KEYBIND[2], BALL_KEYBIND[0], BALL_KEYBIND[1]))
        elif i in precise_layers:
            # AML を通らないので「→ 自動で CLICK へ」は付けない
            out.append(pill(ball_cx, cy, BALL_PRECISE[2].format(xy_scale or "減速"),
                            BALL_PRECISE[0], BALL_PRECISE[1], min_w=CW[3] - 20))
        elif i == aml:
            out.append(pill(ball_cx, cy, BALL_BUTTONS[2], BALL_BUTTONS[0], BALL_BUTTONS[1], min_w=CW[3] - 20))
        elif name == "BLE":
            out.append(pill(ball_cx, cy, BALL_VOLUME[2], BALL_VOLUME[0], BALL_VOLUME[1], min_w=CW[3] - 20))
        else:
            cw = 72; ch = 22
            px = CX[3] + 10; py = cy - ch // 2
            out.append(rect(px, py, cw, ch, BALL_CURSOR[0], rx=11,
                            stroke=BALL_CURSOR[1], stroke_width="0.8"))
            out.append(text(px + cw // 2, cy + 4, BALL_CURSOR[2],
                            anchor="middle", size=11, bold=True, fill=BALL_CURSOR[1]))
            out.append(text(px + cw + 8, cy + 4, BALL_AUTO[2], size=10, fill=BALL_AUTO[1]))

        # column dividers
        for cx_div in CX[1:]:
            out.append(line(cx_div, ry, cx_div, ry + ROW_H))

    # outer border (drawn last to sit on top of row backgrounds)
    out.append(rect(0, 0, W, H, "none", rx=10, stroke=C_BORDER, stroke_width="1"))

    # footer
    fy = TITLE_H + HEAD_H + n * ROW_H + PAD
    out.append(text(PAD, fy,
                    "★ = 層0（ベース層は接続先ごとに自動で MAC/WIN）　　スクロール = NUM / NAV 層で有効",
                    size=10, fill=C_MUTED))

    out.append('</svg>')
    return "\n".join(out)


def main():
    ktext = KEYMAP.read_text(encoding="utf-8")
    otext = OVERLAY.read_text(encoding="utf-8")
    names = parse_display_names(ktext)
    aml, scroll, pan, gesture, keybind, precise, xy_scale = parse_overlay(otext)
    svg = build(names, aml, scroll, pan, gesture, keybind, precise, xy_scale)
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"Written: {OUTPUT}  ({len(names)} layers, aml={aml}, scroll={sorted(scroll)}, "
          f"pan={sorted(pan)}, gesture={sorted(gesture)}, keybind={sorted(keybind)}, "
          f"precise={sorted(precise)} @ {xy_scale})")

if __name__ == "__main__":
    main()
