# キーマップ変更 は使えないと思っておいた方がいい（JIS対応＆特定レイヤでのキーマップ等が壊れうる）
https://nickcoutsos.github.io/keymap-editor/


# zmk-config-moNa2-v2

moNa2（右手トラックボール付き分割キーボード）用の ZMK キーマップ設定です。
**JIS運用 / Mac・Windows 切替 / DYA Studio 対応**。

---

<img src="keymap-drawer/mona2_jis.svg">

---

<img src="keymap-drawer/mona2_behavior.svg">

---

<img src="keymap-drawer/mona2_statemachine.svg">

---

## レイヤー構成

| # | 名称 | 起動方法 |
|---|---|---|
| 0 | **MAC** | 接続先で自動（BT0・BT4・USB の macOS/iOS） |
| 1 | **WIN** | 接続先で自動（BT1〜3・USB の Windows）／ BLE 層の `W` |
| 2 | **O24**（代替レイアウト） | `Q`+`P` 同時押しでトグル |
| 3 | **SYM** 記号 | `Space` 長押し |
| 4 | **NUM** 数字 | `Enter` 長押し |
| 5 | **NAV-M** 矢印(Mac) | `英数` or `かな` 長押し（MAC ベース時） |
| 6 | **NAV-W** 矢印(Win) | `英数` or `かな` 長押し（WIN ベース時） |
| 7 | **CLICK** クリック | トラックボール操作で自動遷移（AML）／ `Del` or `B` の一つ右 長押し |
| 8 | **BLE/設定** | `英数`+`かな` 同時押し |
| 9 | **GESTURE PAN** | `P` 長押し |
| 10 | **GESTURE SNAP (Mac)** | `Q` 長押し（MAC ベース時） |
| 11 | **GESTURE SNAP (Win)** | `Q` 長押し（WIN ベース時） |
| 12 | **PRECISE** 精密モード | `F` 長押し（400ms） |

> 2026-12: 旧 MOUSE（AML）と旧 CLICK を 7 番の CLICK 層に統合し、未使用の CURSOR を削除（15→13層）。

---

## 主な機能

### Mac / Windows 切替

ベース層（MAC/WIN）は **接続先ごとに自動で切り替わり**ます（[zmk-feature-default-layer](https://github.com/cormoran/zmk-feature-default-layer)）。
起動時・スリープ復帰時・再接続時・BT 切替時のどれでも、何も押さずにその接続先の層になります。

BLE 層（`英数`+`かな` 長押し）の最上段で接続先を選びます：

| キー | 接続先 | ベース層 |
|---|---|---|
| Y | BT0（MacBook） | MAC |
| U | BT1（私用PC） | WIN |
| I | BT2（社用PC） | WIN |
| O | BT3（未定） | WIN |
| P | BT4（iPhone） | MAC |
| — | USB | OS 判定（macOS・iOS → MAC / それ以外 → WIN） |

- 上の割り当ては初期値です（`src/default_layer_seed.c` が未設定の項目にだけ書き込む）。[Web UI](https://cormoran.github.io/zmk-feature-default-layer/) から **書き込みなしで**変更できます。
- 一時的に WIN 層にしたいときは BLE 層の **`W`（TO WIN）**。次に接続先が変わると自動の割り当てに戻ります。

---

### ロータリーエンコーダ（左ノブ）

| 使用中のレイヤー | ノブの動作 |
|---|---|
| MAC / WIN / SYM / NUM / CLICK / GESTURE / PRECISE | スクロール（上下） |
| **NAV-M / NAV-W / BLE** | **音量調整** |

---

### トラックボール

| 状態 | 動作 |
|---|---|
| 通常 | マウスカーソル移動 |
| NUM / NAV 層中 | スクロール（慣性スクロール対応） |
| `P` 長押し中 | **パン**（2D 自由スクロール） |
| `Q` 長押し中 | **ウィンドウスナップ**（Rectangle / Win+矢印） |
| `Del` or `B`の一つ右 長押し中 | **クリック層**（カーソル移動しながら指でクリック） |
| クリック層で `C` 押下中 | **パン**（2D 自由スクロール） |
| `F` 長押し中（400ms） | **精密モード**（カーソルが 1/3 速 + 右手クリック） |

トラックボールを動かすと **CLICK 層へ自動遷移**（AML）、500ms 静止で元に戻ります。

#### クリック層（CLICK）

入り方は2通りです。

- **自動（AML）**: トラックボールを動かすと入り、500ms 静止で抜ける
- **長押し**: `Del`（右手）または `B` の一つ右のキー（caps_word の位置・左手）。タップ時は元の機能＝Del / caps_word

層中もトラックボールでカーソルは普通に動きます。

| 手 | キー | 動作 |
|---|---|---|
| 左 | `S` / `D` / `F` | 左クリック / 中クリック / 右クリック |
| 左 | `X` / `V` | 戻る / 進む |
| 左 | `C` | 押している間 **パン**（2D 自由スクロール） |
| 左 | `F` 長押し（400ms） | **精密モード**（右クリックは離した時に出る） |
| 右 | `J` / `K` / `L` | 左クリック / 中クリック / 右クリック |
| 右 | `M` / `.` | 戻る / 進む |

**AML 中の注意**: 上のクリック用キー（左 `S D F X V C`・右 `J K L M .`）は押しても AML が抜けません。そのため `S` を押したままボールを動かせばドラッグできます。
代わりに、ボールを止めてから 500ms 以内は、これらのキーで文字を打てません。打ち始めは `英数`/`かな` など他のキーを押せば、AML が抜けて普通に入力できます。

#### 精密モード（PRECISE）

`F`（左手人差し指）を **400ms 長押し**すると精密モードに入り、トラックボールのカーソル速度が **1/3** になります。細かい位置合わせ・小さいUI要素のクリック・ドラッグ用です。左手で `F` を押さえたまま、右手でボールを操作しつつクリックできます。

| 手 | キー | 動作 |
|---|---|---|
| 右 | `J` / `K` / `L` | 左クリック / 中クリック / 右クリック |
| 右 | `M` / `.` | 戻る / 進む |

タップ（短押し）は通常どおり `F` が入力されます。長押し判定は `tap-preferred` 方式なので、**他のキーを押しても精密モードには落ちません**（時間経過でのみ発動）。`D`+`F` の Shift+Tab コンボ（timeout 50ms）も従来どおり先に成立します。

> 長押し時間は `config/mona2.keymap` の `prec_ht` の `tapping-term-ms`、カーソル速度は `boards/shields/mona2/mona2_r.overlay` の `zip_xy_scaler 1 3` で調整できます。

#### ウィンドウスナップ ジェスチャー

`Q` を押したままトラックボールを弾く方向でスナップ先が変わります：

| ストローク方向 | Mac（Rectangle） | Windows |
|---|---|---|
| ← | 左半分 | 左半分 |
| → | 右半分 | 右半分 |
| ↑ | 最大化 | 最大化 |
| ↓ | 中央（1/2） | 元のサイズに戻す |

> **斜め（↖↗↙↘）について**: キーマップ設定上は四隅スナップを定義しているが、利用中のジェスチャーモジュールが上下左右の **4方向のみ**を認識する実装のため、現状は発火しない（既知の制限）。本家 kot149 に `v1-8way` ブランチが存在するため、将来解消できる可能性がある（未検証）。

> Mac は [Rectangle](https://rectangleapp.com/) が必要です（デフォルトショートカット `Ctrl+Option+矢印`）。

---

### コンボ

| 同時押し | 動作 |
|---|---|
| `S` + `D` | Tab |
| `D` + `F` | Shift + Tab |
| `J` + `K` | コピー（Mac: ⌘C / Win: Ctrl+C） |
| `K` + `L` | ペースト（Mac: ⌘V / Win: Ctrl+V） |
| `英数` + `かな` | tap = Esc / hold = BLE 層 |

---

### WIN 層の左下キー

長押し = **Ctrl**、単押し = **Enter**。打鍵直後でも Ctrl として効くので、素早い `Ctrl+S` などもそのまま使えます。
Ctrl+クリックは、キーを 0.2 秒ほど押してからクリックしてください（マウスクリックはキー入力扱いではないため）。

---

### NUM 層（`Enter` 長押し）

```
F1   F2   F3   F4   F5                 KP*  7    8    9    KP+
F6   F7   F8   F9   F10          KP=   0    4    5    6    KP-
F11  F12  ;    :    —    App     _     KP.  1    2    3    KP/
                                       Enter                Del
```

`;` `:` は Shift で `+` `*`（JIS）。

---

### NAV 層（矢印・右手）

```
ESC  —   ↑   —   [Mission Control/タスクビュー]    —  [スクショW]  ↑  [スクショ範囲]  [スクショ全画面]
Home ←   ↓   →  End                           Mute  ←   ↓   →    —
Shift PgUp PgDn  —   —                              🔅  ⏮   ⏯   ⏭  🔆
```

左手は逆T字配列、右手は IJKL 逆T字＋メディアキー。

---

## 書き込み方法

1. このリポジトリへ push すると GitHub Actions が自動でファームウェアをビルド
2. Actions の完了後、実行ページ下部の **Artifacts > firmware** をダウンロード
3. **`settings_reset.uf2` を左右両方に先に書き込む**
4. `mona2_l-*.uf2` → 左手、`mona2_r-*.uf2` → 右手
   （黒い自作個体は左手 `mona2_l_diy-*.uf2` / 右手 `mona2_r_diy-*.uf2`。Bluetooth 名が `moNa2-DIY` になり、チャタリング対策のデバウンスが長めになる）
5. BLE を再ペアリング（BT0=MacBook / BT1=私用PC / BT2=社用PC / BT4=iPhone）

> **層の番号を変えたファームを書いたとき**（2026-12 の 15→13層化など）は、`settings_reset` を使わない場合でも DYA Studio でキーマップを **初期値に戻して**ください。Studio で保存した編集は層番号で記録されているため、ずれた層に当たります。

> **ZMK v0.4 移行版（2026-08）を初めて書き込むときは手順3が必須です。** Zephyr 3.5 → 4.1 で設定領域の構造が変わっているため、`settings_reset` を挟まないと起動しない・挙動が壊れる可能性があります。BLE ペアリングは全消去されます。

---

## DYA Studio でのキーマップ変更

[DYA Studio](https://studio.dya.cormoran.works/) を使うと、**ファームウェアを焼き直さずに**ブラウザから設定を変更できます。

> **⚠️ キーマップ・コンボ・マクロの編集は USB 接続で行ってください。**
> 無線でも接続はできますが（`ZMK_STUDIO_TRANSPORT_BLE` は既定で有効）、物理レイアウトのような大きいデータの読み込みが BLE では時間切れになり、「物理レイアウトを読み込み中…」のまま止まります。トラックボール感度などの軽い調整は無線でも可能です。

### 接続手順

1. **右手側**を USB ケーブルで PC に接続（Studio は中央側とだけ通信します）
2. Chrome / Edge など WebUSB 対応ブラウザで <https://studio.dya.cormoran.works/> を開く
3. `英数`+`かな` で BLE 層に入り、**`studio_unlock`**（`L` の右隣）を押して解錠
4. DYA Studio 側で「Connect」→ USB デバイスとして mona2 を選択

### 編集できるもの

| タブ | 内容 |
|---|---|
| Keymap | キーマップとレイヤー |
| **Combo** | **コンボの追加・編集・削除**（スロット0〜7が下表の既定、8〜15が自由枠） |
| **Macro** | **マクロの作成・編集・削除**。キーへの割当は `&rmacro <スロット番号>` |
| Trackball | 感度・軸の向き・オートマウスレイヤー |
| Encoder | ノブの回転動作をレイヤーごとに |
| Connection | BLE プロファイル、OSごとのデフォルトレイヤー |
| 診断 | チャタリング検出、センサー状態、デバイス情報、フリーズ履歴、スタック使用量 |

### コンボの既定スロット

`config/mona2.keymap` の `runtime_combo_defaults` で定義され、フラッシュ直後から有効です。

| Slot | 動作 | キー位置 |
|---|---|---|
| 0 | Tab | `S`+`D` |
| 1 | Shift+Tab | `D`+`F` |
| 2 | tap=Esc / hold=BLE層 | `英数`+`かな` |
| 3 / 4 | コピー（Mac / Win） | `J`+`K` |
| 5 / 6 | ペースト（Mac / Win） | `K`+`L` |
| 7 | O24 トグル | `Q`+`P` |

> **⚠️ DYA Studio で保存した内容は `.keymap` より常に優先されます。** リポジトリ側の値へ戻すには Web UI の "Reset to Default"、または `settings_reset.uf2` を書き込んでください。
>
> スロット2（`英数`+`かな`）は **BLE層＝`studio_unlock` への唯一の入口**です。Studio でこれを壊すと Studio に入れなくなりますが、`settings_reset.uf2` で復旧できます。

詳細: [`docs/keymap-phase1.md`](docs/keymap-phase1.md)

---

## COROPIT をお使いの方

`mona2_r.overlay` の以下の行のコメントアウトを外してください：

```dts
invert-x;
invert-y;
```

---

## 設計ドキュメント

詳細な設計思想・実装経緯・今後の拡張案: [`docs/keymap-phase1.md`](docs/keymap-phase1.md)

---

## 補足

- `boards/shields/mona2/mona2.keymap` は旧デフォルトキーマップ（7層）です。実際に動作するのは `config/mona2.keymap`（13層）です。
