#!/usr/bin/env python3
"""
moNa2 レイヤーの入り方 (Layer map) SVG Generator.

keymap-drawer/mona2_statemachine.svg を出力する。
以前は矢印で層どうしを結ぶ状態遷移図だったが、線が交差して追いにくかったので
「ベース層 / 押している間だけ / 自動・トグル」の3グループにカードを並べる形に作り直した。
見た目は DYA Studio に合わせたダーク・フラット。

中身は静的な定義 (下の BASE / HOLD / OTHER)。層や入り方を変えたらここも直すこと。
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT   = Path(__file__).parent.parent
OUTPUT = ROOT / "keymap-drawer" / "mona2_statemachine.svg"

# ── Design tokens (DYA Studio 風) ───────────────────────────────────────────────
FONT    = '-apple-system, "Segoe UI", "Hiragino Sans", "Noto Sans JP", Roboto, sans-serif'
C_BG    = "#1e1e1e"
C_CARD  = "#2b2b2b"
C_LINE  = "#3d3d3d"
C_TEXT  = "#e8e8e8"
C_MUTED = "#9a9a9a"
C_CHIP  = "#1e1e1e"

ACCENT = {
    "base": "#58a6ff",
    "sym":  "#3fb950",
    "nav":  "#f0883e",
    "ball": "#bc8cff",
    "pan":  "#39c5cf",
    "snap": "#db61a2",
    "ble":  "#f85149",
}

# ── Content ─────────────────────────────────────────────────────────────────────
# (名前, アクセント, 入り方チップ, 補足1, 補足2)
BASE = [
    ("MAC", "base", "BT0 · BT4 · USB(macOS/iOS)", "BT0 = MacBook / BT4 = iPhone", "層 0。修飾キーは ⌘ ⌃ ⌥"),
    ("WIN", "base", "BT1〜3 · USB(Windows ほか)", "BT1 = 私用PC / BT2 = 社用PC / BT3", "層 1。BLE 層の W でも手動で WIN へ"),
]

HOLD = [
    ("SYM",            "sym",  "Space 長押し",        "記号・数字段", ""),
    ("NUM",            "sym",  "Enter 長押し",        "F1〜F12・右手テンキー", "ボールはスクロール"),
    ("NAV-M / NAV-W",  "nav",  "英数 or かな 長押し", "矢印・ナビ・メディア", "ボールはスクロール / ノブは音量"),
    ("CLICK",          "ball", "Del or caps 長押し",  "左右の手でクリック", "C を押している間はパン"),
    ("PRECISE",        "ball", "F 長押し (400ms)",    "カーソル 1/3 速", "右手でクリック"),
    ("PAN",            "pan",  "P 長押し",            "ボールで 2D スクロール", ""),
    ("SNAP-M / SNAP-W", "snap", "Q 長押し",           "ボールを弾いてウィンドウ整列", "Mac は Rectangle"),
    ("BLE",            "ble",  "英数 + かな 長押し",  "接続先の切替・Studio 解錠", "ノブは音量"),
]

OTHER = [
    ("CLICK (自動)", "ball", "ボールを動かす", "500ms 止めると元の層へ", "左 S D F X V C / 右 J K L M . は押しても抜けない"),
    ("O24",          "nav",  "Q + P でトグル", "代替配列", "もう一度 Q + P で戻る"),
]

# ── Layout ──────────────────────────────────────────────────────────────────────
W       = 880
PAD     = 20
GAP     = 12
TITLE_H = 44
SEC_H   = 30


def t(x, y, s, size=13, weight=400, fill=C_TEXT, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family=\'{FONT}\' font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'dominant-baseline="middle">{escape(s)}</text>')


def text_w(s, size):
    """ざっくりした文字幅の見積もり (全角 ≈ 1em / 半角 ≈ 0.58em)。"""
    return sum(size if ord(ch) > 0x2000 else size * 0.58 for ch in s)


def chip(x, y, label, size=12):
    w = text_w(label, size) + 18
    return (f'<rect x="{x}" y="{y - 11}" width="{w:.0f}" height="22" rx="11" '
            f'fill="{C_CHIP}" stroke="{C_LINE}"/>'
            + t(x + 9, y + 0.5, label, size=size, fill=C_TEXT))


def card(x, y, w, h, name, accent, trigger, sub1, sub2):
    col = ACCENT[accent]
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{C_CARD}" stroke="{C_LINE}"/>',
        f'<rect x="{x}" y="{y + 10}" width="3" height="{h - 20}" rx="1.5" fill="{col}"/>',
        t(x + 16, y + 22, name, size=15, weight=700, fill=col),
        chip(x + 16, y + 50, trigger),
    ]
    if sub1:
        out.append(t(x + 16, y + 78, sub1, size=12, fill=C_TEXT))
    if sub2:
        out.append(t(x + 16, y + 97, sub2, size=11, fill=C_MUTED))
    return out


def section(y, label, note=""):
    out = [t(PAD, y + SEC_H / 2, label, size=13, weight=700, fill=C_TEXT)]
    if note:
        out.append(t(PAD + text_w(label, 13) + 12, y + SEC_H / 2, note, size=11, fill=C_MUTED))
    return out


def grid(y, items, cols, h):
    cw = (W - PAD * 2 - GAP * (cols - 1)) / cols
    out = []
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        out += card(PAD + c * (cw + GAP), y + r * (h + GAP), cw, h, *it)
    rows = (len(items) + cols - 1) // cols
    return out, rows * h + (rows - 1) * GAP


def build():
    body = []
    y = TITLE_H
    body += section(y, "ベース層", "接続先 (BT プロファイル / USB) で自動。起動・スリープ復帰・再接続のたびに合わせる")
    y += SEC_H
    g, gh = grid(y, BASE, 2, 112)
    body += g
    y += gh + 22

    body += section(y, "押している間だけ", "離すと元の層へ戻る。M/W は今のベース層で切り替わる")
    y += SEC_H
    g, gh = grid(y, HOLD, 4, 112)
    body += g
    y += gh + 22

    body += section(y, "自動 / トグル")
    y += SEC_H
    g, gh = grid(y, OTHER, 2, 112)
    body += g
    y += gh + PAD

    H = int(y)
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" rx="10" fill="{C_BG}"/>',
        t(PAD, 24, "moNa2 — レイヤーの入り方", size=17, weight=700),
        *body,
        "</svg>",
    ]
    return "\n".join(out)


def main():
    OUTPUT.write_text(build(), encoding="utf-8")
    print(f"Written: {OUTPUT}")


if __name__ == "__main__":
    main()
