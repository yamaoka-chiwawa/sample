# ccbi_dump.py 使い方

CocosBuilder で作成された `.ccbi`（コンパイル済みバイナリ）ファイルのノード構造・プロパティを人間が読める形で出力するツール。Cocos Creator エディタでシーンを手動構築する際の参照情報として使う。

---

## 実行方法

```bash
# 単一ファイル
python ai/tools/ccbi_dump.py Resources/TitleScene.ccbi

# 全ccbiファイル一括
python ai/tools/ccbi_dump.py Resources/*.ccbi
```

依存ライブラリ不要（Python 3.10+ 標準ライブラリのみ）。

---

## 対象ファイル

| ファイル | サイズ | 内容 |
|---|---|---|
| `Resources/BattleScene.ccbi` | 718 B | バトル画面（リザルトボタン） |
| `Resources/TitleScene.ccbi` | 800 B | タイトル画面（背景、ロゴ、STARTボタン） |
| `Resources/SelectStoryScene.ccbi` | 835 B | ストーリー選択画面 |
| `Resources/ResultScene.ccbi` | 1,336 B | リザルト画面（Next, Tweet, MoreGames） |
| `Resources/SelectScene.ccbi` | 2,089 B | メイン選択画面（Battle, Boss, Ranking, Menu, Change, Story） |
| `Resources/SelectSubScene.ccbi` | 2,210 B | サブメニュー画面（お知らせ, レビュー, ギャラリー, ストーリー, ライセンス） |

---

## 出力の読み方

### 全体構造

```
=== TitleScene.ccbi ===
Sequences:                           ← アニメーションシーケンス一覧
  [0] "Default Timeline" (duration: 10, id: 0) [AUTO-PLAY]

Node: TitleScene                     ← ルートノード（クラス名）
  Properties:                        ← ノードのプロパティ
    contentSize = (100%, 100%) type=PERCENT (SIZE)
    ...
  Children:                          ← 子ノード（インデントでネスト）
    Node: CCSprite
      Properties:
        displayFrame = "title_bg.png" (SPRITEFRAME)
```

### プロパティの書式

```
プロパティ名 = 値 (型名)
プロパティ名 = 値 (型名, platform: IOS)   ← プラットフォーム限定
```

### よく出るプロパティ型

| 型名 | 意味 | 値の例 |
|---|---|---|
| `POSITION` | 座標 | `(50, 20) type=PERCENT` |
| `SIZE` | サイズ | `(100%, 100%) type=PERCENT` |
| `SCALE_LOCK` | スケール | `(1, 1) type=ABSOLUTE` |
| `CHECK` | bool値 | `True` / `False` |
| `SPRITEFRAME` | スプライト画像 | `"title_bg.png"` |
| `COLOR3` | RGB色 | `(255, 255, 255)` |
| `BLOCK_CONTROL` | ボタンコールバック | `"tappedStartButton" target=DOCUMENT_ROOT events=32` |
| `STRING` | 文字列（ボタンタイトル等） | `"START"` |
| `FONT_TTF` | TTFフォント名 | `"Helvetica"` |
| `FLOAT_SCALE` | 解像度対応float | `36 type=MULTIPLY_RESOLUTION` |

### メンバ変数割り当て

```
Node: CCControlButton (memberVar: mStartControlButton, assign: DOCUMENT_ROOT)
```

- `memberVar` — C++側で `onAssignCCBMemberVariable` で取得される変数名
- `assign` — `DOCUMENT_ROOT`（シーンクラス自身）or `OWNER`（オーナー）

### Position/Size の type

**Position type:**
- `RELATIVE_BOTTOM_LEFT` — 左下原点の絶対座標
- `PERCENT` — 親ノードサイズに対する百分率

**Size type:**
- `ABSOLUTE` — 固定ピクセル
- `PERCENT` — 親ノードサイズに対する百分率
- `MULTIPLY_RESOLUTION` — 解像度スケール倍

---

## Cocos Creator での活用

出力結果から以下の情報を読み取り、Cocos Creator エディタでノードを配置する：

1. **ノード階層** — `Children:` のネスト構造をそのまま再現
2. **座標・サイズ** — `POSITION`, `SIZE` の値と type を参照して Widget や Transform を設定
3. **画像** — `SPRITEFRAME` の値で使用アセットを特定
4. **ボタン** — `BLOCK_CONTROL` のセレクタ名を TypeScript のイベントハンドラ名にマッピング
5. **メンバ変数** — `memberVar` 名を `@property` デコレータのノード参照に対応付け
