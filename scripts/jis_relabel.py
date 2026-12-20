#!/usr/bin/env python3
"""
keymap-drawer がパースした yaml のキーラベルを「JIS-OSで実際に出る文字」に
差し替えるスクリプト。

keymap-drawer は US(ANSI)基準でキーコードを描画するため、JIS運用だと記号が
`Sft+1` `[` `INT1` のように出て読めない。このスクリプトで JIS グリフへ変換する。

使い方:
    python jis_relabel.py <入力(US版yaml)> <出力(JIS版yaml)>
"""
import re
import sys
import yaml

# keymap-drawer の US 表記 -> JIS で実際に出る文字。
# keymap-drawer は記号キーを ZMK のキーコード名 (LBKT, SEMI ...) で出すので、その名前で引く
US_TO_JIS = {
    "Sft+1": "!", "Sft+2": '"', "Sft+3": "#", "Sft+4": "$", "Sft+5": "%",
    "Sft+6": "&", "Sft+7": "'", "Sft+8": "(", "Sft+9": ")",
    "LBKT": "@", "RBKT": "[", "NON US HASH": "]",
    "Sft+LBKT": "`", "Sft+RBKT": "{", "Sft+NON US HASH": "}",
    "EQUAL": "^", "Sft+EQUAL": "~", "MINUS": "-", "Sft+MINUS": "=",
    "SEMI": ";", "Sft+SEMI": "+", "SQT": ":", "Sft+SQT": "*",
    "INT1": "\\", "Sft+INT1": "_", "INT3": "¥", "Sft+INT3": "|",
    "COMMA": ",", "Sft+COMMA": "<", "DOT": ".", "Sft+DOT": ">",
    "FSLH": "/", "Sft+FSLH": "?",
}

# 記号以外の読みにくい名前 (修飾キー・メディアキー・OS 別ショートカット)
COMMON = {
    "LSHFT": "Shift", "RSHFT": "Shift", "LCTRL": "Ctrl", "RCTRL": "Ctrl",
    "LANG1": "かな", "LANG2": "英数", "BSPC": "⌫", "DEL": "Del", "ESC": "Esc",
    "PG UP": "PgUp", "PG DN": "PgDn", "APP": "App", "PSCRN": "PrtSc",
    "MUTE": "Mute", "PP": "⏯", "PREV": "⏮", "NEXT": "⏭",
    "BRI DN": "明るさ−", "BRI UP": "明るさ＋",
    "MULTIPLY": "*", "DIVIDE": "/", "PLUS": "+",
    "OUT TOG": "USB/BT", "BT CLR": "BT消去", "BT CLR ALL": "BT全消去",
    "Caps Word": "Caps", "Alt+PSCRN": "窓SS",
    "Gui+Sft+3": "⌘⇧3", "Gui+Sft+4": "⌘⇧4", "Gui+Sft+S": "Win⇧S",
    "Gui+⇥": "Win+Tab", "Ctl+↑": "Ctrl+↑",
    # コンボ
    "TAB": "Tab", "Sft+TAB": "⇧Tab", "ESC": "Esc",
    "Gui+C": "⌘C", "Gui+V": "⌘V", "Ctl+C": "Ctrl+C", "Ctl+V": "Ctrl+V",
}
MAC_MODS = {"LGUI": "⌘", "RGUI": "⌘", "LALT": "⌥", "RALT": "⌥"}
WIN_MODS = {"LGUI": "Win", "RGUI": "Win", "LALT": "Alt", "RALT": "Alt"}
# テンキー層は KP_ 接頭辞が外れて EQUAL/MINUS/DOT になるので、JIS 変換より先に引く
NUM_KEYS = {"EQUAL": "=", "MINUS": "-", "DOT": "."}


# keymap-drawer は &lt/&mo で層に入るキーしか「押さえているキー」(held) として塗らない。
# 独自 hold-tap やコンボで入るキーもここで塗る。キーは層名 (見出しの「· 名前 —」の部分)
EXTRA_HELD = {
    "CLICK": [26],      # 「B の一つ右」(clk_caps 長押し)。Del(41) は keymap-drawer が塗る
    "BLE":   [38, 39],  # 英数 + かな 長押し (コンボ)
    "NAV-M": [38, 39],  # 英数・かな のどちらの長押しでも入る (keymap-drawer は片方しか塗らない)
    "NAV-W": [38, 39],
}


# 塗るだけでは入り方が分からないキーに添える文字。BLE は2キー同時押し(コンボ)で入る
HELD_LABEL = {
    ("BLE", 38): {"t": "英数", "h": "同時押し"},
    ("BLE", 39): {"t": "かな", "h": "同時押し"},
}


def layer_short_name(heading: str) -> str:
    m = re.search(r"·\s*(\S+)\s*—", heading)
    return m.group(1) if m else heading


def label_map(layer: str) -> dict:
    m = dict(US_TO_JIS)
    m.update(COMMON)
    m.update(WIN_MODS if ("WIN" in layer or "-W" in layer) else MAC_MODS)
    if "NUM" in layer:
        m.update(NUM_KEYS)
    return m


def conv(item, m):
    if isinstance(item, str):
        return m.get(item, item)
    if isinstance(item, dict):
        for f in ("t", "h", "s"):
            if isinstance(item.get(f), str):
                item[f] = m.get(item[f], item[f])
    return item


def main():
    data = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
    data.pop("layout", None)  # 物理レイアウトは -j で外部指定する
    for name, keys in data.get("layers", {}).items():
        m = label_map(name)
        keys = [conv(k, m) for k in keys]
        # &to WIN は keymap-drawer だと「WIN / toggle」と出て紛らわしいので「→ WIN」に
        keys = [{"t": "→ WIN"} if isinstance(k, dict) and k.get("t") == "WIN" and k.get("h") == "toggle"
                and "BLE" in name else k for k in keys]
        for pos in EXTRA_HELD.get(layer_short_name(name), []):
            if pos < len(keys):
                keys[pos] = dict(HELD_LABEL.get((layer_short_name(name), pos), {}), type="held")
        data["layers"][name] = keys
    common = dict(US_TO_JIS)
    common.update(COMMON)
    for c in data.get("combos", []) or []:
        if "k" in c:
            c["k"] = conv(c["k"], common)
    yaml.safe_dump(data, open(sys.argv[2], "w", encoding="utf-8"),
                   allow_unicode=True, sort_keys=False)


if __name__ == "__main__":
    main()
