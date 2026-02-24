# Cocos Creator プロジェクトセットアップ手順

マイグレーション（Cocos2d-x 3.8 → Cocos Creator 3.8.8）で生成された `creator-project/` のアセット・スクリプトを、Cocos Creator エディタ上で動作させるための手順書。現在のCocos Creatorプロジェクトは `game/` ディレクトリ。

---

## Step 1: Cocos Dashboard & Cocos Creator のインストール

1. [Cocos Creator ダウンロードページ](https://www.cocos.com/en/creator-download) にアクセス
2. **Cocos Dashboard** のインストーラをダウンロード（macOS用 `.dmg`）
3. `.dmg` を開き、`CocosDashboard.app` を `/Applications` にドラッグ
4. Cocos Dashboard を起動 → Cocosアカウントでログイン（未登録なら新規作成）
5. Dashboard 左メニューの **「エディタ」** タブ → **Creator 3.8.8** の「ダウンロード」ボタンをクリック
6. ダウンロード完了まで待機（約1〜2GB）

**参考リンク:**
- [インストール手順（公式）](https://docs.cocos.com/creator/3.8/manual/en/getting-started/install/)
- [Cocos Dashboard の使い方（公式）](https://docs.cocos.com/creator/3.8/manual/en/getting-started/dashboard/)

---

## Step 2: プロジェクトを作成して開く

Dashboardで新規プロジェクトを作成し、`creator-project/` からアセットをコピーする。

```
1. Dashboard → 「プロジェクト」タブ → 「新規プロジェクト」
2. テンプレート: 「Empty (2D)」を選択
3. プロジェクト名: game
4. 保存場所: リポジトリのルートディレクトリ（例: ~/src/github.com/yuuki-arc/mikumo-burst-remake）
5. Creator バージョン: 3.8.8
6. 「作成」ボタン
```

プロジェクトが開いたら**一旦エディタを閉じて**、以下の作業を行う。

**`.git` ディレクトリの削除**

Cocos Creatorは新規プロジェクト作成時に `.git` ディレクトリを自動生成する。リポジトリルート配下にネストした `.git` があると、親リポジトリから `git add` できない（Gitがサブモジュールとして扱おうとするため）。削除すること:

```bash
rm -rf game/.git
```

次に、`creator-project/` からアセットと設定をコピーする:

```bash
REPO=~/src/github.com/yuuki-arc/mikumo-burst-remake
NEW_PROJECT=$REPO/game
OLD_PROJECT=$REPO/creator-project

# アセットとスクリプトをコピー
cp -r $OLD_PROJECT/assets/* $NEW_PROJECT/assets/

# 設定ファイルをマージ
cp -r $OLD_PROJECT/settings/v2/packages/* $NEW_PROJECT/settings/v2/packages/

# tsconfig.jsonをコピー
cp $OLD_PROJECT/tsconfig.json $NEW_PROJECT/tsconfig.json
```

生成されるメタデータディレクトリ（`library/`, `local/`, `temp/`, `build/`, `profiles/`, `native/`）は `game/.gitignore` で除外済みのため、リポジトリを汚さない。

その後、Dashboardから再度プロジェクトを開く。

---

## Step 3: プロジェクト設定の確認

エディタが開いたら:

1. メニュー **「プロジェクト」→「プロジェクト設定」**
2. **「Project Data」タブ:**
   - デザイン解像度（Design Resolution）: `640 x 1240`
   - Fit Height: **ON** (チェック)
   - Fit Width: **ON** (チェック)
   - ※ 両方ONでSHOW_ALL動作: 縦横比を維持し、画面に収まるようスケーリング。余白は黒帯になる
3. **「Feature Cropping」タブ:** 必要なモジュールが有効か確認（チェックを外したモジュールはビルド・プレビュー時に除外される）
   - 2D: ON
     - 2D Particle System: ON
   - UI: ON
   - Tween: ON
   - Audio: ON
   - 3D, Physics等: OFF（不要）

---

## Step 4: アセットの確認

エディタ下部の **「アセット」パネル** で以下を確認:

```
assets/
  ├── audio/          ← mp3ファイルが認識されているか
  ├── effects/        ← .effectファイル3つ
  ├── fonts/          ← .fnt + .png
  ├── particles/      ← .plist 2つ
  ├── scripts/        ← .tsファイル21個
  ├── textures/       ← アトラス(.plist+.png)と単体画像
  └── data/           ← scenario.json
```

**アトラスの確認:**
- `textures/characters/persona2.plist` をクリック → Inspectorで「SpriteAtlas」として認識されているか確認
- 認識されない場合: `.plist`を右クリック → 「インポート設定」 → タイプを「SpriteAtlas」に変更

---

## Step 5: シーンファイルの作成（8シーン）

これが最も手間のかかる作業。各シーンについて同じ手順を繰り返す。

> **詳細なノード構成は `game/assets/scenes/SCENE_SETUP_GUIDE.md` を参照。**

### 共通手順

1. **「アセット」パネル** で `assets/scenes/` フォルダを右クリック → **「作成」→「Scene」**
2. シーン名を入力（例: `TitleScene`）
3. ダブルクリックでシーンを開く

---

### 5-1. TitleScene の作成（最もシンプル）

```
1. scenes/ で右クリック → 作成 → Scene → 名前「TitleScene」
2. ダブルクリックで開く
3. Hierarchyパネルの「Canvas」を選択
   → Design Resolution は Step 3 のプロジェクト設定で設定済み
     （Cocos Creator 3.x では Canvas コンポーネントに Design Resolution 設定はない）
   ※ Canvas 配下にデフォルトで「Camera」ノードがあるが、
     2D レンダリングに必要なため削除せずそのまま残すこと

4. 背景ノード作成:
   - Hierarchyで Canvas を右クリック → 「ノードを作成」→「2D」→「Sprite」
   - 名前を「Background」に変更
   - Inspectorの Sprite コンポーネント → SpriteFrame 欄に
     assets/textures/singles/title_bg.png をドラッグ
   - Sprite コンポーネントの Size Mode を「CUSTOM」に変更
   - UITransform の Content Size を 640 x 1240 に設定
   - ※ Canvas と同じデザイン解像度なので全画面をカバーする。
     ウィンドウリサイズ時のスケーリングは Canvas + Fit Height が自動で処理する

5. ロゴ作成:
   - 同様に Sprite ノードを作成 → 名前「Logo」
   - title_logo.png をドラッグ
   - Sprite コンポーネントの Size Mode を「CUSTOM」に変更
   - UITransform の Content Size を 598 x 220 に設定
   - 位置: X=0, Y=310

6. スタートボタン作成:
   - Canvas右クリック → 「ノードを作成」→「UI」→「Button」
   - 名前「StartButton」
   - UITransform の Content Size を 500 x 110 に設定
   - 位置: X=0, Y=-340
   - cc.Sprite コンポーネント:
     - Sprite Frame: freebu32_4
   - cc.Button コンポーネント:
     - Normal Sprite: freebu32_4
     - Pressed Sprite: freebu32_2
     - Hover Sprite: freebu32_2
     - Disabled Sprite: freebu32_7
   - 子ノード「Label」の設定:
     - UITransform の Content Size を 500 x 110 に設定
     - cc.Label コンポーネント:
       - String: START
       - Font Size: 72

7. パーティクル作成:
   - Canvas右クリック → 「ノードを作成」→「2D」→「Particle 2D」
   - 名前「Particle1」
   - Inspector → ParticleSystem2D → File 欄に
     assets/particles/title_particle1.plist をドラッグ
   - 同様に Particle2 を作成

8. コントローラースクリプトの接続:
   - Hierarchy で「Canvas」を選択
   - Inspector 下部の「Add Component」→「Custom Script」
     → 「TitleSceneController」を選択
   - これでスクリプトがシーンに紐づく

9. ボタンイベントの接続:
   - 「StartButton」を選択
   - Inspector の Button コンポーネント → 「Click Events」→ 「+」ボタン
   - 展開される4つのフィールドを設定:
     - Target: Hierarchy から「Canvas」ノードをドラッグ&ドロップ
     - Component: ドロップダウンから「TitleSceneController」を選択
     - Handler: ドロップダウンから「onStartButton」を選択
     - CustomEventData: 空欄のまま

10. Ctrl+S (Cmd+S) でシーンを保存
```

---

### 5-2. LoadingScene の作成

```
1. Scene「LoadingScene」を作成・開く

2. Background [Sprite: splash.png]
   - Canvas 右クリック → 2D → Sprite → splash.png をドラッグ
   - Size Mode を「CUSTOM」、Content Size を 640 x 1240 に設定

3. LoadingLabel [Label]
   - Canvas 右クリック → 2D → Label
   - string: "Loading..."
   - 画面中央下部に配置

4. コントローラー接続:
   - Canvas → Add Component → LoadingSceneController
   - @property バインディングは不要

5. 保存
```

---

### 5-3. SelectScene の作成

```
1. Scene「SelectScene」を作成・開く

2. ノードを作成:
   - Background [Sprite: select_bg.png] Size Mode=CUSTOM, Content Size=640x1240
   - MenuWindow [Sprite: misc atlas → menu_window フレーム]
   - CharacterSprite [Sprite] 画面中央
   - RankNameLabel [Label: BMFont normal.fnt]
   - RankValueLabel [Label: BMFont large.fnt]
   - StatsGroup [空ノード]
     - BattleCountLabel [Label]
     - TotalRankLabel [Label]
     - TotalTapLabel [Label]
     - TotalBurstLabel [Label]
     - TotalScoreLabel [Label]
   - ChangeBtn [Button: "CHANGE"]
   - BattleBtn [Button: "BATTLE"]
   - BossBtn [Button: "BOSS"]
   - StoryBtn [Button: "STORY"]
   - MenuBtn [Button: "MENU"]
   - RankingBtn [Button: "RANKING"]

3. コントローラー接続:
   - Canvas → Add Component → SelectSceneController
   - @property に各ノードをドラッグ:
     - characterNode ← CharacterSprite
     - rankNameLabel ← RankNameLabel
     - rankValueLabel ← RankValueLabel
     - battleCountLabel ← BattleCountLabel
     - totalRankLabel ← TotalRankLabel
     - totalTapLabel ← TotalTapLabel
     - totalBurstLabel ← TotalBurstLabel
     - totalScoreLabel ← TotalScoreLabel
     - personaAtlas ← assets/textures/characters/persona2.plist をドラッグ

4. ボタンイベント接続（各ボタンごとに）:
   - ChangeBtn → Click Events → Canvas / SelectSceneController / onChangeButton
   - BattleBtn → Click Events → Canvas / SelectSceneController / onBattleButton
   - BossBtn → Click Events → Canvas / SelectSceneController / onBossButton
   - StoryBtn → Click Events → Canvas / SelectSceneController / onStoryButton
   - MenuBtn → Click Events → Canvas / SelectSceneController / onMenuButton
   - RankingBtn → Click Events → Canvas / SelectSceneController / onRankingButton

5. 保存
```

---

### 5-4. BattleScene の作成（最も複雑）

```
1. Scene「BattleScene」を作成・開く

2. レイヤーノードを順番に作成（Canvas の子として、上から下がzIndex順）:

   a) BgLayer [Spriteノード]
      - Add Component → Sprite （画像は実行時にスクリプトが設定）

   b) EnemyLayer [空ノード]
      - 敵スプライトの親。空のNodeでOK

   c) CutInLayer [空ノード]
      - カットインの親。空のNodeでOK

   d) EffectLayer [空ノード]
      - エフェクトの親。空のNodeでOK

   e) HpBarNode [空ノード]
      - 子に HpFrame (Sprite: HPバー枠) と HpFill (Sprite: HPバー塗り) を作成
      - HpFill の Sprite コンポーネント:
        Type → FILLED
        Fill Type → HORIZONTAL
        Fill Start → 0
        Fill Range → 1

   f) BpBarNode [空ノード]
      - 同様に BpFrame と BpFill を作成
      - BpFill も FILLED / HORIZONTAL に設定

   g) PlayerIconNode [空ノード]

   h) GameTimeLabel [Label ノード]
      - 「ノードを作成」→「2D」→「Label」
      - Font に assets/fonts/large.fnt をドラッグ
      - Use System Font: OFF

   i) BattleStartLabel [Label ノード]
      - 同様にLabelを作成、Font = large.fnt
      - active のチェックを外す（初期非表示）

   j) TouchArea [空ノード]
      - Content Size: 640 x 1240
      - Add Component → UITransform（サイズ設定用）

3. コントローラー接続:
   - Canvas → Add Component → BattleSceneController
   - Inspector に @property が一覧表示される
   - 各プロパティに対応するノードをドラッグ:
     - bgLayer ← BgLayer ノード
     - enemyLayer ← EnemyLayer ノード
     - cutInLayer ← CutInLayer ノード
     - effectLayer ← EffectLayer ノード
     - enemyHpFill ← HpFill ノード（のSpriteコンポーネント）
     - playerBpFill ← BpFill ノード（のSpriteコンポーネント）
     - playerIconNode ← PlayerIconNode ノード
     - gameTimeLabel ← GameTimeLabel ノード（のLabelコンポーネント）
     - battleStartLabel ← BattleStartLabel ノード
     - touchArea ← TouchArea ノード

4. アトラス参照（Inspectorの各欄にドラッグ）:
     - bgAtlas ← assets/textures/bg/bg.plist
     - personaAtlas ← assets/textures/characters/persona2.plist
     - enemyAtlas ← assets/textures/characters/enemy2.plist
     - effectAtlas ← assets/textures/effects/battleEffectB0.plist
     - miscAtlas ← assets/textures/misc/misc.plist

5. シェーダーマテリアル接続（任意 - より忠実なエフェクト再現）:
   - assets/effects/ の各 .effect ファイルをダブルクリック
   - Inspector で「マテリアル作成」ボタンを押してMaterialを生成
   - 生成されたMaterialを対応する @property にドラッグ:
     - lensDistortionMaterial ← lens-distortion のマテリアル
     - waveDistortionMaterial ← wave-distortion のマテリアル
     - dissolveUpMaterial ← dissolve-up のマテリアル
   - ※ マテリアルを設定しなくても tween ベースのフォールバックで動作する

6. 保存
```

---

### 5-5. ResultScene の作成

```
1. Scene「ResultScene」を作成・開く

2. ノードを作成:
   - Background [Sprite: result_bg.png] Size Mode=CUSTOM, Content Size=640x1240
   - MenuWindow [Sprite: misc atlas → menu_window]
   - TitleLabel [Label: "BATTLE RESULT"]
   - RankLabel [Label]
   - TapLabel [Label]
   - BurstLabel [Label]
   - ScoreLabel [Label]
   - SelectButton [Button: "SELECT"]

3. コントローラー接続:
   - Canvas → Add Component → ResultSceneController
   - @property:
     - rankLabel ← RankLabel
     - tapLabel ← TapLabel
     - burstLabel ← BurstLabel
     - scoreLabel ← ScoreLabel
   - SelectButton → Click Events → Canvas / ResultSceneController / onSelectButton

4. 保存
```

---

### 5-6. MenuScene の作成

```
1. Scene「MenuScene」を作成・開く

2. ノードを作成:
   - Background [Sprite: select_bg.png]
   - InfoButton [Button: "INFO"]
   - ReviewButton [Button: "REVIEW"]
   - CreditsButton [Button: "CREDITS"]
   - BackButton [Button: "BACK"]

3. コントローラー接続:
   - Canvas → Add Component → MenuSceneController
   - 各ボタン → Click Events:
     - InfoButton → onInformationButton
     - ReviewButton → onReviewButton
     - CreditsButton → onCreditsButton
     - BackButton → onBackButton

4. 保存
```

---

### 5-7. SelectStoryScene の作成

```
1. Scene「SelectStoryScene」を作成・開く

2. ノードを作成:
   - Background [Sprite: select_bg.png]
   - ScrollView [UI → ScrollView コンポーネント]
     - Content (ScrollView自動生成)
       - EpisodeBtn1 [Button: "Episode 1"]
       - EpisodeBtn2 [Button: "Episode 2"] ...
   - BackButton [Button: "BACK"]

3. コントローラー接続:
   - Canvas → Add Component → SelectStorySceneController
   - EpisodeBtnN → Click Events → onEpisodeSelected
   - BackButton → Click Events → onBackButton

4. 保存
```

---

### 5-8. StoryScene の作成

```
1. Scene「StoryScene」を作成・開く

2. ノードを作成:
   - Background [Sprite: avg1.png]
   - CharacterSprite [Sprite: 空] 画面中央下部
   - TextLabel [Label]
     - Overflow: CLAMP
     - Enable Wrap Text: ON
     - 画面下部にテキストエリアとして配置
   - TouchArea [空ノード]
     - UITransform: size 640x1240（全画面タッチ領域）
   - BackButton [Button: "BACK"]

3. コントローラー接続:
   - Canvas → Add Component → StorySceneController
   - @property:
     - textLabel ← TextLabel
     - characterSprite ← CharacterSprite（のSpriteコンポーネント）
     - touchArea ← TouchArea
     - personaAtlas ← assets/textures/characters/persona2.plist
   - BackButton → Click Events → onBackButton

4. 保存
```

---

## Step 6: プレビュー確認

1. メニュー **「プロジェクト」→「プロジェクト設定」→「Project Data」**
   - **起動シーン（Start Scene）** を `TitleScene` に設定
2. エディタ上部の **▶ ボタン** をクリック（またはブラウザプレビュー）
3. Chrome DevTools のモバイルエミュレータ（640x1240）で確認

### チェック項目

- [ ] Title画面: BGM再生、パーティクル表示、Startボタン動作
- [ ] Select画面: キャラ表示、ランク表示、Changeボタンでキャラ切替アニメーション
- [ ] Battle画面: タップでSE再生、HP/BPバー動作、エフェクト表示
- [ ] バースト: BP 500到達 → カットインアニメーション → 2秒間ダメージ15
- [ ] バトル終了: 10秒カウントダウン or 敵HP 0 → Result画面遷移
- [ ] Result画面: スコア表示、ランク更新、Selectに戻るボタン
- [ ] Menu画面: Info/Back ボタン動作
- [ ] Story画面: テキスト表示、タップでページ送り

---

## Step 7: プラットフォームビルド

### Web Mobile

1. メニュー **「プロジェクト」→「ビルド」**
2. プラットフォーム: **Web Mobile**
3. 起動シーン: TitleScene
4. 「ビルド」→「実行」
5. ブラウザで `http://localhost:xxxx` が開く

### iOS

1. ビルドパネル → プラットフォーム: **iOS**
2. Bundle Identifier: `co.yuukiar.mikumoburst`
3. Orientation: Portrait のみ
4. 「ビルド」→ `build/ios/` に Xcode プロジェクトが生成
5. Xcode で開く → 署名設定 → 実機 or シミュレータで実行

### Android

1. ビルドパネル → プラットフォーム: **Android**
2. Package Name: `co.yuukiar.mikumoburst`
3. Target API Level: 26以上
4. 「ビルド」→ `build/android/` に Android Studio プロジェクトが生成
5. Android Studio で開く → 署名設定 → 実機で実行

---

## 作業量の目安

| シーン | 難易度 | 目安時間 |
|--------|--------|---------|
| TitleScene | 低 | 10分 |
| LoadingScene | 低 | 5分 |
| SelectScene | 中 | 20分 |
| BattleScene | 高 | 30分 |
| ResultScene | 低 | 10分 |
| MenuScene | 低 | 5分 |
| SelectStoryScene | 低 | 10分 |
| StoryScene | 中 | 15分 |
| **合計** | | **約2時間** |

---

## トラブルシューティング

### アトラス(.plist)が認識されない

Cocos2d-x形式の `.plist` + `.png` がCreatorで正しくSpriteAtlasとして認識されない場合:
1. TexturePacker等で `.plist` を再エクスポート（Cocos Creator形式を選択）
2. または、Creator内でSpriteAtlasを新規作成し、個別スプライトをドラッグ

### パーティクル(.plist)が動作しない

Creator の `ParticleSystem2D` はCocos2d-x形式のパーティクルplistをサポートしているが、テクスチャ埋め込み形式が異なる場合がある:
1. plistをテキストエディタで開き、`textureImageData` キーがあれば埋め込み形式
2. 埋め込みの場合: テクスチャを別ファイルとして抽出し、plistの `textureFileName` キーで参照

### BMFont(.fnt)の表示がおかしい

1. `.fnt` ファイルをテキストエディタで開く
2. `page` 行の `file=` が `.png` ファイル名と一致しているか確認
3. Creator内でFontアセットとして正しく認識されているか確認
