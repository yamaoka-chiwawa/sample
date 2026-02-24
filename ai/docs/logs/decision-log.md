# Decision Log

## 2026-02-20

### 1. Cocos Creator プロジェクトの開き方を既存ディレクトリ直接オープンに変更

#### 背景

`cocos-creator-setup-guide.md` の Step 2 で、Cocos Creator プロジェクトの開き方として2つの方法が記載されていた:
- 方法A（旧推奨）: 別ディレクトリに新規プロジェクトを作成し、ファイルをコピー
- 方法B（旧上級者向け）: リポジトリ内の `creator-project/` を直接 Dashboard から開く

方法Aだとメタデータがリポジトリ外の別ディレクトリに作られ、ソースコードの変更管理が二重になる問題があった。

#### 決定

方法B（既存ディレクトリを直接開く）を推奨方法に変更し、方法A（別ディレクトリに新規作成）は代替手段に格下げした。

#### 理由

- `creator-project/.gitignore` に `library/`, `local/`, `temp/`, `build/`, `profiles/`, `native/` が既に記載されており、自動生成メタデータは git 管理外になる
- ソースコード（`assets/` 配下の `.ts` やアセット）の変更履歴をこのリポジトリで一元管理できる
- 別ディレクトリとのファイルコピー・同期の手間が不要になる
- マイグレーション作業の過程を git で追跡しやすい

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の Step 2 を更新（方法A/Bの推奨順を入れ替え）
- 既存のプロジェクト構造やコードへの影響はなし

### 2. Cocos Creator 3.8.x の実際のUI表記に合わせてタブ名・モジュール名を修正

#### 背景

`cocos-creator-setup-guide.md` の Step 3「プロジェクト設定の確認」に記載されていたタブ名・モジュール名が、実際の Cocos Creator 3.8.x のUIと一致していなかった:

- 「一般」タブ → 実際には存在しない
- 「エンジンモジュール」タブ → 実際には存在しない
- モジュール名「Particle 2D」→ 実際のUIでは階層構造で表示

#### 決定

Step 3 および Step 6 のタブ名・モジュール名を、実際の Cocos Creator 3.8.x エディタのUIに合わせて修正した。

- 「一般」タブ → **「Project Data」タブ**
- 「エンジンモジュール」タブ → **「Feature Cropping」タブ**
- 「Particle 2D」→ **「2D > 2D Particle System」**（2Dカテゴリの子項目）

#### 理由

- 実際のエディタUIで確認した結果、ガイド作成時に参照した情報が古いか不正確だった
- ガイド通りに操作しても該当のタブ・項目が見つからず、セットアップ作業の妨げになる

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の Step 3、Step 6 を修正
- 既存のプロジェクト構造やコードへの影響はなし

### 3. .gitignore の汎用パターンを /proj.android/ プレフィックス付きに限定

#### 背景

Cocos Creator マイグレーション作業を別マシンで行うためリポジトリを clone したところ、`creator-project/assets/` の中身が空だった。調査の結果、ルートの `.gitignore` 40行目 `assets/` がパス制限なしのパターンであるため、`creator-project/assets/` にも再帰的にマッチし、全アセット（TypeScript、テクスチャ、音声等 122ファイル）が git 管理から除外されていたことが判明した。

この `assets/` ルールは元々 Cocos2d-x の Android ビルドで生成される `proj.android/assets/` を除外する目的だった。同セクションの `libs/`, `bin/`, `obj/`, `gen/`, `out/` や Eclipse 設定ファイル（`.classpath`, `.project`, `.cproject`）も同様にパス制限なしで、将来的に `creator-project/` 内で衝突する可能性があった。

#### 決定

ルートの `.gitignore` の cocos2d-x セクション（37〜45行目）を、全て `/proj.android/` プレフィックス付きに変更した。

- `assets/` → `/proj.android/assets/`
- `libs/` → `/proj.android/libs/`
- `bin/` → `/proj.android/bin/`
- `obj/` → `/proj.android/obj/`
- `gen/` → `/proj.android/gen/`
- `out/` → `/proj.android/out/`
- `.classpath` → `/proj.android/.classpath`
- `.project` → `/proj.android/.project`
- `.cproject` → `/proj.android/.cproject`

#### 理由

- Cocos Creator の `assets/` はソースコード（TypeScript）やテクスチャ等のソースファイルを含むため、git 管理が必須
- `.meta` ファイルも UUID でアセットを参照するため、別マシンでの作業にはコミットが必要
- パス制限なしのパターンは意図しないディレクトリを除外するリスクがある
- `/proj.android/` に限定することで、Android ビルド出力の除外は維持しつつ Creator プロジェクトへの影響を排除できる

#### 影響

- `/.gitignore` の cocos2d-x セクションを修正（9パターン）
- `creator-project/assets/` 以下が git 追跡可能になる（git add が必要）
- `proj.android/` 配下のビルド出力は引き続き除外される
- 既存の追跡済みファイルへの影響はなし

### 4. Cocos Creator プロジェクトの保存場所をリポジトリルート直下 game/ に統一

#### 背景

`cocos-creator-setup-guide.md` の Step 2 で、2つの方法（既存ディレクトリを直接開く / 新規プロジェクト作成後にファイルコピー）が記載されていた。新規プロジェクト作成の方法を採用し、リポジトリルート直下に `game/` ディレクトリとしてCocos Creatorプロジェクトを作成した。

その際、Cocos Creatorが新規プロジェクト作成時にデフォルトで `.git` ディレクトリを自動生成することが判明した。リポジトリルート配下にネストした `.git` が存在すると、Gitがサブモジュールとして扱おうとするため、親リポジトリから `git add game/` が機能しない問題が発生した。

#### 決定

1. Step 2 の手順を新規プロジェクト作成後にファイルコピーする方法に一本化した。
2. `.git` ディレクトリの削除ステップを追加した。
3. プロジェクトの保存場所をリポジトリルート直下（`game/`）とし、プロジェクト名を `game` に統一した。

#### 理由

- `.git` の自動生成はCocos Creatorのデフォルト動作であり、リポジトリ内にプロジェクトを作成する場合は必ず遭遇する問題
- 手順に記載しないと、同じ問題で躓くリスクがある

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の Step 2 を更新（手順の一本化、`.git` 削除手順の追加、パスの更新）
- Step 5 の参照パスを `creator-project/` から `game/` に変更
- 既存のプロジェクト構造やコードへの影響はなし

### 5. dissolve-up.effect の UBO メンバー並び替えで暗黙パディングを排除

#### 背景

Cocos Creator 3.8.8 でプロジェクトを開いた際、`dissolve-up.effect` に対して以下の2つのエラーが発生した:

1. `EFX2205: UBO 'FragConstants' introduces implicit padding: 4 bytes before 'tintColor'`
2. `download failed: import://72/72045b31-0193-48d1-9fc6-638712dacaba.json`（effect のインポート失敗に起因する連鎖エラー）

原因は UBO `FragConstants` のメンバー順序。3つの `float`（12 bytes）の後に `vec4 tintColor` が続いており、std140 レイアウトルールにより 16 byte 境界へのアラインのため 4 bytes の暗黙パディングが挿入されていた。

#### 決定

UBO メンバーの並び替えにより、暗黙パディングを排除した。`vec4` 型を先にまとめ、`float` 型を後に配置する順序に変更。

変更前:
```glsl
uniform FragConstants {
    vec4 mainColor;
    float progress;
    float edgeSoftness;
    float tintProgress;
    vec4 tintColor;       // ← 4 bytes の暗黙パディング発生
};
```

変更後:
```glsl
uniform FragConstants {
    vec4 mainColor;
    vec4 tintColor;       // ← vec4 同士をまとめて配置
    float progress;
    float edgeSoftness;
    float tintProgress;
};
```

#### 理由

- std140 レイアウトでは vec4 は 16 byte 境界にアラインされる必要がある
- 同じサイズの型をまとめることでパディングが不要になる
- シェーダー内の参照コードは名前ベースのアクセスのため、並び替えだけで動作に影響なし
- 他の effect ファイル（`wave-distortion.effect`, `lens-distortion.effect`）にはパディング問題なし

#### 影響

- `creator-project/assets/effects/dissolve-up.effect` を修正
- `game/assets/effects/dissolve-up.effect` を修正（同一内容の同期コピー）
- シェーダーの動作・見た目への影響はなし

### 6. デザイン解像度を HD アセットに合わせて 640x1240 に変更

#### 背景

HD アセット（`resources-iphonehd/`）は 640x1240 で作成されている。元の Cocos2d-x v3.8 では、デザイン解像度を 320x480 に設定し `setContentScaleFactor(2)` で自動スケーリングする仕組みだったが、Cocos Creator 3.x にはこの `contentScaleFactor` の仕組みが存在しない。

#### 決定

デザイン解像度を 320x480 から **640x1240** に変更した。

#### 理由

- Cocos Creator 3.x では `setContentScaleFactor()` に相当する機能がないため、デザイン解像度とアセットの解像度を一致させる必要がある
- HD アセットが 640x1240 で作成されているため、デザイン解像度もこれに合わせるのが自然
- スクリプト側は `view.getVisibleSize()` で相対計算しているため、デザイン解像度の変更によるコード修正は不要

#### 影響

- ドキュメント（`cocos-creator-setup-guide.md`、`SCENE_SETUP_GUIDE.md`）の解像度記載を修正
- スクリプトへの影響はなし（相対計算のため）

### 7. Step 5-1 の Canvas / Camera / Widget の記述を Cocos Creator 3.x の実際のUIに修正

#### 背景

`cocos-creator-setup-guide.md` の Step 5-1（TitleScene のセットアップ）に、Cocos Creator 3.x の実際のUIと一致しない記述が3点あった:

1. Canvas コンポーネントに Design Resolution を設定する手順 → Canvas コンポーネントにはこの設定項目がない（プロジェクト設定で行う）
2. Widget の設定手順がテキスト入力前提 → 実際のUIはアイコンボタン式
3. デフォルトの Camera ノードを削除する指示 → 削除すると描画されなくなる

#### 決定

Step 5-1 の記述を Cocos Creator 3.x の実際のUIに合わせて修正した。

- Canvas コンポーネントに Design Resolution 設定がある旨の記述を削除し、プロジェクト設定で設定済みである旨を明記
- Camera ノードは削除せず残す旨の注記を追加
- Widget の設定手順を、アイコンボタン式UIに合わせた具体的な操作手順に変更

#### 理由

- ガイド通りに操作すると存在しない設定項目を探すことになり、セットアップ作業の妨げになる
- Camera ノードを削除すると 2D シーンが描画されなくなるため、誤った指示を放置すると作業が滞る
- Widget のUI操作が実際と異なると、正しく全画面配置を設定できない

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の Step 5-1 を修正
- `game/assets/scenes/SCENE_SETUP_GUIDE.md` の TitleScene 手順を修正
- 既存のプロジェクト構造やコードへの影響はなし

### 8. 背景ノードの全画面表示を Widget から Content Size 手動設定方式に変更

#### 背景

背景ノードを全画面表示するために Widget コンポーネントで上下左右を 0 にストレッチする方法を採用したところ、Content Size が 0x0 になる問題が発生した。Cocos Creator の GitHub リポジトリにも類似の報告（Issue #1549）があり、Widget によるストレッチと Sprite の Size Mode の組み合わせで Content Size が正しく計算されないケースがある。

#### 決定

背景ノードの全画面表示には Widget を使用せず、Sprite の Size Mode を **CUSTOM** にして Content Size を **640x1240** に手動設定する方式に変更した。画面サイズへの自動スケーリングは Canvas の Fit Height 設定が担当する。

#### 理由

- Widget のストレッチ設定では Content Size が 0x0 になる問題が再現性をもって発生する
- Content Size を手動設定する方法は確実に動作し、Widget の不具合に依存しない
- Canvas + Fit Height の組み合わせで、異なる画面サイズへのスケーリングは自動的に処理される
- デザイン解像度（640x1240）に合わせた固定サイズ指定は、意図が明確で保守しやすい

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の背景ノード設定手順を Widget から Content Size 手動設定に変更
- `game/assets/scenes/SCENE_SETUP_GUIDE.md` の全シーンの背景ノード指示を同様に変更
- 既存の実装済みシーンがある場合は、Widget を削除して Content Size を手動設定する修正が必要

### 9. Step 5-1 のロゴ・スタートボタン・ボタンイベント接続を Cocos Creator 3.x の座標系・UIに修正

#### 背景

`cocos-creator-setup-guide.md` の Step 5-1（TitleScene）において、ロゴ・スタートボタン・ボタンイベント接続の記述に複数の問題があった:

1. **ロゴ（項目5）**: 座標が Cocos2d-x の左下原点（X=320, Y=930）のまま。Cocos Creator 3.x は anchor 0.5:0.5 で画面中央が原点。また Content Size の指定が欠落
2. **スタートボタン（項目6）**: 座標・サイズ・Sprite/Button コンポーネントの設定・子ノード Label の設定が欠落しており、手順が簡略すぎた
3. **ボタンイベント接続（項目9）**: Click Events のフィールド名が実際の Cocos Creator 3.x Inspector UI と不一致（「ターゲットノード」→ Target、「メソッド」→ Handler 等）。操作方法の説明も不正確

#### 決定

Step 5-1 の項目5・6・9を、Cocos Creator 3.x の座標系・UIに合わせて修正した。

- **ロゴ**: Content Size 598x220（HD画像1196x440の半分）を明記。位置を X=0, Y=310 に変更
- **スタートボタン**: Content Size 500x110、位置 X=0, Y=-340 を追加。cc.Sprite（freebu32_4）、cc.Button（Normal/Pressed/Hover/Disabled の各スプライト）、子ノード Label（Font Size 72）の設定を詳細に記載
- **ボタンイベント接続**: フィールド名を Inspector の正式ラベル（Target / Component / Handler / CustomEventData）に修正。Target はドラッグ&ドロップ操作であることを明記

#### 理由

- Cocos Creator 3.x では Canvas の anchor point が 0.5:0.5 のため、画面中央が原点（X=0, Y=0）。旧座標（左下原点）の値をそのまま使うとノードが画面外に配置される
- ボタンの見た目や状態遷移にはスプライトの明示的な指定が必要
- Click Events の UI フィールド名が実際と異なると、正しいイベント接続ができない

#### 影響

- `ai/docs/cocos-creator-setup-guide.md` の Step 5-1 項目5・6・9を修正
- `game/assets/scenes/SCENE_SETUP_GUIDE.md` の Logo・StartButton の記述を修正
- 既存のプロジェクト構造やコードへの影響はなし

### 10. ccbi ダンプツールの作成と解析結果の保存

#### 背景

Cocos2d-x → Cocos Creator マイグレーションにあたり、CocosBuilder で作成された `.ccbi` ファイル（6個）のノード構造・プロパティを把握する必要がある。`.ccbi` はバイナリ形式で直接読めないため、パースして人間が読める形に変換するツールが必要だった。

#### 決定

1. `ai/tools/ccbi_dump.py` を作成した。Cocos2d-x の `CCBReader.cpp` / `CCNodeLoader.cpp` のパース処理を忠実に Python に移植し、ノード階層・プロパティ・メンバ変数割り当て・アニメーションシーケンスをインデント付きツリー形式で出力する。
2. 全6ファイルの解析結果を `ai/workspaces/ccbi-dump/` に保存した。
3. 使い方ドキュメントを `ai/docs/ccbi-dump-usage.md` に作成した。

対象ファイルと解析結果:

| ccbi ファイル | 解析結果 | 主要ノード |
|---|---|---|
| `Resources/BattleScene.ccbi` | `ai/workspaces/ccbi-dump/BattleScene.txt` | BattleScene + CCControlButton(tappedResultButton) |
| `Resources/TitleScene.ccbi` | `ai/workspaces/ccbi-dump/TitleScene.txt` | TitleScene + CCSprite(title_bg, title_logo) + CCControlButton(tappedStartButton) |
| `Resources/SelectStoryScene.ccbi` | `ai/workspaces/ccbi-dump/SelectStoryScene.txt` | SelectStoryScene + CCControlButton(tappedBackButton) |
| `Resources/ResultScene.ccbi` | `ai/workspaces/ccbi-dump/ResultScene.txt` | ResultScene + CCControlButton(tappedSelectButton, tappedMoreGamesButton, tappedSocialButton) |
| `Resources/SelectScene.ccbi` | `ai/workspaces/ccbi-dump/SelectScene.txt` | SelectScene + CCControlButton(Battle, Boss, Ranking, Menu, Change, SelectStory) |
| `Resources/SelectSubScene.ccbi` | `ai/workspaces/ccbi-dump/SelectSubScene.txt` | SelectSubScene + CCControlButton(Back, Information, Review, Credit, Gallery, Story) |

#### 理由

- `.ccbi` のバイナリ構造は `CCBReader.cpp` に完全な参照実装があり、Python への移植で正確なパースが可能
- 解析結果をテキストファイルとして保存しておくことで、Cocos Creator でシーンを手動構築する際にいつでも参照できる
- 各シーンのノード階層、座標（PERCENT/ABSOLUTE）、使用スプライト、ボタンセレクタ名が一覧でき、Creator 側の実装計画が立てやすい

#### 影響

- 新規ファイル: `ai/tools/ccbi_dump.py`, `ai/docs/ccbi-dump-usage.md`, `ai/workspaces/ccbi-dump/*.txt`（6ファイル）
- 既存のプロジェクト構造やコードへの影響はなし

---
