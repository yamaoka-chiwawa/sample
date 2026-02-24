# Cocos2d-x 3.8 → Cocos Creator 3.8.x マイグレーション計画

## Context

Mikumo Burst Remakeを **Cocos2d-x 3.8 (C++)** から **Cocos Creator 3.8.x (TypeScript)** へ完全移行する。現在のゲームは2Dポートレート型タップバトルゲーム（320x480基準）で、C++約9,668行・16シーン・141アセットで構成されている。

**決定事項:**
- ターゲット: Cocos Creator 3.8.x（最新安定版）
- 外部サービス（AppC Cloud, Google Analytics, DeployGate）: すべて削除
- 対応プラットフォーム: Web + iOS + Android
- 言語: C++ → TypeScript への完全書き換え

**見積もり:** TypeScript約1,850行（外部サービス削除・SceneLoaderボイラープレート不要・TypeScriptの簡潔さにより大幅減）

---

## Phase 0: プロジェクト作成とアセット移行

**ゴール:** Cocos Creatorプロジェクトを作成し、全アセットをインポートして正常に読み込めることを確認する。

### 手順

1. **Cocos Creator 3.8.xプロジェクト作成** — リポジトリ内に `creator-project/` として「Empty (2D)」テンプレートで作成
2. **プロジェクト設定** — デザイン解像度: 320x480ポートレート、Canvas: Fit Height = true
3. **HDアセットのみ使用**（`resources-iphonehd/`）— Creatorが自動でマルチ解像度対応するためSD/HD二重管理は不要
4. **アセットインポート:**

```
assets/
  textures/
    bg/               -- bg.png + bg.plist（スプライトアトラス）
    characters/       -- persona2, enemy2 のアトラス
    effects/          -- battleEffectB0 アトラス
    misc/             -- misc アトラス
    singles/          -- title_bg, title_logo, select_bg, result_bg, アイコン類, ストーリー画像等
  fonts/              -- normal.fnt+png, large.fnt+png（BMFont）
  audio/
    bgm/              -- 5曲 (.mp3)
    se/               -- 6効果音 (.mp3)
    voice/            -- 36音声 (.wav) ※i01-i34, u01-u36
  particles/          -- title_particle1.plist, title_particle2.plist
  scenes/             -- 各シーンファイル（エディタで作成）
  scripts/            -- TypeScriptソース（後続フェーズで作成）
  data/               -- scenario.json（ストーリーデータ、ローカルバンドル）
```

5. **アトラス変換確認** — Cocos2d-x形式の`.plist`+`.png`はCreatorでも読めるが、互換性を検証。非互換ならTexturePackerで再エクスポート
6. **パーティクルplist検証** — Creator の `ParticleSystem2D` でCocos2d-xのplistが読み込めるか確認。埋め込みテクスチャ形式が異なる場合は抽出して別参照に変更

### 検証
- エディタでスプライトアトラスのフレームをシーンに配置→描画確認
- ブラウザで320x480ポートレートプレビュー→解像度スケーリング確認
- テストスクリプトで音声再生確認

---

## Phase 1: コアシステムと定数

**ゴール:** ゲーム全体の基盤となる定数・列挙型・シングルトンマネージャ・永続データストアを移植する。

### 作成ファイル

| ファイル | 元ファイル | 内容 |
|---------|----------|------|
| `scripts/core/GameConstants.ts` | `Constant.h` | 全ゲーム定数（GAME_TIME=10, DEFAULT_ENEMY_HP=900等）、CharaSelect/BattleMode/ImagePersona等の列挙型、アセット名マップ（画像/音声/ボイスリスト） |
| `scripts/core/GameManager.ts` | `GameManager.h/.cpp` | シングルトン。charaSelect, battleMode, battleRank, battleDamagePoint, tapCount, burstCount |
| `scripts/resources/UserDataStore.ts` | `UserDataStore.h/.cpp` | `sys.localStorage` + `JSON.parse/stringify` で永続化。battleCount, rankList（キャラ別）, totalRank/Score/Tap/Burst |

### 主なAPI対応

| Cocos2d-x | Cocos Creator |
|-----------|---------------|
| `static const` / `#define` | `export const` / `export enum` |
| `CC_SYNTHESIZE(type, var, Var)` | private field + getter/setter |
| `UserDefault::getInstance()->setIntegerForKey()` | `sys.localStorage.setItem(key, JSON.stringify(value))` |
| `arc4random() % n` | `Math.floor(Math.random() * n)` |

### 検証
- GameManager生成→値の読み書き確認
- UserDataStoreでlocalStorageへの保存・読込確認
- 全定数値が元の`Constant.h`と一致していること

---

## Phase 2: サウンド・エフェクト・ファクトリクラス

**ゴール:** オーディオ・視覚エフェクト・オブジェクト生成のユーティリティ層を構築する。

### 作成ファイル

| ファイル | 元ファイル | 内容 |
|---------|----------|------|
| `scripts/resources/SoundManager.ts` | `SoundManager.h/.cpp` | BGM再生（AudioSource, volume=0.3）、SE再生（playOneShot, volume=1.0）、ボイス再生、プリロード。`resources.load<AudioClip>()` でロード |
| `scripts/resources/EffectManager.ts` | `EffectManager.h/.cpp` | アトラスからのフレームアニメーション生成。effectName-0, effectName-1...のスプライトフレームを順番に表示し自動削除 |
| `scripts/factory/CharacterCreator.ts` | `CharacterCreator.h/.cpp` | スプライトノード生成。スケール3種（DOUBLE=1.5, NORMAL=1.0, HALF=0.6） |
| `scripts/factory/TextCreator.ts` | `TextCreator.h` | BMFontラベル生成（normal/large） |
| `scripts/factory/BattleActionCreator.ts` | `BattleActionCreator.h/.cpp` | **Tweenシステム**でアクション再現（後述） |

### Actionシステム → Tweenシステム対応表

| Cocos2d-x Action | Cocos Creator Tween |
|------------------|---------------------|
| `Sequence::create(a, b)` | `tween(node).then(a).then(b)` |
| `Spawn::create(a, b)` | `tween(node).parallel(tweenA, tweenB)` |
| `DelayTime::create(1.0)` | `.delay(1.0)` |
| `MoveTo/MoveBy` | `.to(dur, {position: ...})` / `.by(dur, {position: ...})` |
| `ScaleTo` | `.to(dur, {scale: new Vec3(s,s,1)})` |
| `FadeOut/FadeIn` | UIOpacity component + `.to(dur, {opacity: 0/255})` |
| `BezierBy` | カスタムtween（onUpdateコールバックでベジェ計算） |
| `TintTo` | Sprite colorプロパティをtween |
| `CallFunc` | `.call(() => {...})` |
| `RemoveSelf` | `.call(() => node.destroy())` |
| `ProgressFromTo` | Sprite fillRange をtwenで補間 |
| `CardinalSplineBy` | 位置ベースの連続byで再現 |

### グリッドエフェクト移行戦略（重要）

元のゲームはCocos2d-x固有のグリッドエフェクトを使用しているが、Creatorに直接の等価物がない。

| 元エフェクト | 用途 | Creator代替 |
|-------------|------|-------------|
| `Lens3D` + `Waves3D` | 敵出現 | **初期:** スケールバウンス + フェードイン（`.to(0.5, {scale:1.2}, {easing:'backOut'}).to(0.2, {scale:1})`）。**Phase 7で:** カスタムGLSLシェーダー |
| `Shaky3D` / `ShakyTiles3D` | ダメージ | **位置シェイク:** 0.05秒間隔のランダムオフセットby()を5回連鎖（元の`damageToEnemy3()`のCardinalSplineByと同等のフィーリング） |
| `FadeOutUpTiles` | 敵撃破 | **初期:** TintTo白 + 上方移動 + フェードアウト。**Phase 7で:** ディゾルブシェーダー |

### 検証
- テストシーンでBGM/SE再生確認
- フレームアニメーションエフェクトの生成→再生→自動削除確認
- 各BattleActionCreator tweenを目視確認

---

## Phase 3: アクタークラス（プレイヤー・エネミー）

**ゴール:** PlayerBattleInfo、EnemyCharacter系クラスを移植する。

### 設計方針
元のコードでは`cocos2d::Ref`を継承したデータモデルクラス（Nodeではない）。Creatorでも**プレーンTypeScriptクラス**（Componentではなく）として実装し、Node参照を保持するデータモデルとする。

### 作成ファイル

| ファイル | 内容 |
|---------|------|
| `scripts/actor/PlayerBattleInfo.ts` | rank, bp, tapCount, burstCount, アイコン/カットインNodeの参照。`upBpGauge()`: bp += BP_INCREMENT + floor(rank/5) |
| `scripts/actor/EnemyCharacter.ts` | hp, maxHp, imageNode。HP計算: Normal=900+random(0-9)*10+floor(rank/10)*50, Boss=10000+floor(rank/10)*50 |
| `scripts/actor/EnemyNormalCharacter.ts` | EnemyCharacter継承。19種の通常敵からランダム選択 |
| `scripts/actor/EnemyBossCharacter.ts` | EnemyCharacter継承。ボス敵（Hecatoncheir_3L） |

### 検証
- PlayerBattleInfo生成→スプライトノード生成確認
- EnemyNormalCharacter生成→rank 2でHP=900〜990の範囲確認
- EnemyBossCharacter生成→HP=10000確認

---

## Phase 4: タイトルシーンとセレクトシーン

**ゴール:** 最初のプレイアブルフロー（タイトル画面→キャラ選択画面）を構築する。

### シーン遷移方式

| Cocos2d-x | Cocos Creator |
|-----------|---------------|
| `Director::replaceScene(TransitionCrossFade::create(0.5, scene))` | `director.loadScene('SceneName')` + カスタムクロスフェードオーバーレイ |
| `*SceneLoader::createScene()` + CCBLoader | 不要（エディタで.sceneファイルを直接構築） |

### 作成ファイル

| ファイル | 内容 |
|---------|------|
| `scenes/TitleScene.scene` | エディタで構築: 背景, ロゴ, Startボタン, パーティクル×2 |
| `scripts/scene/TitleSceneController.ts` | BGM "bgm_title"再生、SE/ボイスプリロード、Startボタン→SelectScene遷移 |
| `scenes/SelectScene.scene` | エディタで構築: 背景, キャラスプライト, ランク表示, 統計情報, ボタン群 |
| `scripts/scene/SelectSceneController.ts` | BGM "bgm_select"再生、キャラ切替アニメーション、ランク/統計表示、バトル/ボス/ストーリー/メニュー遷移 |
| `scripts/core/SceneTransition.ts` | 共通シーン遷移ユーティリティ（クロスフェード） |

### 検証
- タイトル画面: BGM再生、パーティクル描画、Startボタン動作
- セレクト画面: キャラ表示、ランク表示、Changeボタンでキャラ切替アニメーション
- Battleボタンで次のシーンに遷移

---

## Phase 5: バトルシーン（コアゲームプレイ）

**ゴール:** ゲームの核心であるバトルループ全体を移植する。最大かつ最重要のフェーズ。

### シーン構造（ZOrder対応）

```
Canvas (320x480)
  BgLayer (zIndex: 0)      -- ランダム背景（bg アトラスから7種）
  EnemyLayer (zIndex: 1)   -- 敵スプライト
  CutInLayer (zIndex: 2)   -- バーストカットイン×3（初期非表示）
  EffectLayer (zIndex: 3-5) -- ヒットエフェクト（動的生成）
  HpBarLayer (zIndex: 6)   -- 敵HPバー（Sprite fillType=HORIZONTAL）
  BpBarLayer (zIndex: 7)   -- プレイヤーBPバー + アイコン
  StatusLayer (zIndex: 9)  -- タイマーラベル
  TouchArea               -- 全画面タッチハンドラ
```

### 作成ファイル

| ファイル | 内容 |
|---------|------|
| `scenes/BattleScene.scene` | エディタで上記構造を構築 |
| `scripts/scene/BattleSceneController.ts` | **約400行** — 以下のロジックを実装 |

### BattleSceneController 実装内容

1. **初期化:** initBackground(), initPlayerInfo(), initEnemy(), initStatusLayer()
2. **"BATTLE START!" アニメーション** → setupGame()でタッチ有効化・タイマー開始
3. **タッチハンドラ** (`Node.EventType.TOUCH_START`):
   - burstTime == 0 → normal damage(10), normal SE/エフェクト
   - burstTime > 0 → burst damage(15), burst SE/エフェクト
   - SE再生、ヒットエフェクト生成（EffectManager）
   - 敵HP減算→HPバーtween（`fillRange`を補間、**前のtweenをstop**してから開始）
   - BP増加→BPバーtween
   - "TAP!" or "BURST!!" テキスト生成→上方フェードアウト
   - 敵ダメージシェイク（位置ベースtween）
4. **1秒タイマー** (`schedule`): gameTime--, burstTime--、タイマーラベル更新、バースト中は色をマゼンタに
5. **毎フレーム更新** (`update`): BP==MAX_PLAYER_BP でバースト発動チェック、敵HP==0で撃破チェック
6. **バーストメカニクス:**
   - burstCutInFlg = true → カットインtween再生 → 完了後 burstCutInFlg = false
   - burstCount++, BP=0, burstTime=MAX_BURST_TIME(2), gameTime += 1（最大5回）
7. **バトル終了:** gameTime<=0 or 敵HP==0 → 統計をGameManagerに保存 → BGM停止 → ResultScene遷移

### HP/BPバーの実装

`Sprite` を `type=FILLED, fillType=HORIZONTAL` で使用し、`fillRange` をtweenで補間:
```typescript
tween({fillRange: hpSprite.fillRange})
  .to(0.5, {fillRange: newPercent / 100}, {
    onUpdate: (target) => { hpSprite.fillRange = target.fillRange; }
  }).start();
```
**注意:** 連打時にtwenが競合しないよう、新しいtween開始前に既存tweenをstopする。

### 検証
- Normal/Bossバトル開始→"BATTLE START!"アニメーション
- タップでSE再生、エフェクト表示、HP/BPバー更新
- BP 500到達でカットインアニメーション→バーストモード2秒間
- バースト中はダメージ15、タイマーラベルがマゼンタ
- 10秒カウントダウン→バトル終了→ResultScene遷移
- 敵HP 0で撃破アニメーション→ResultScene遷移

---

## Phase 6: リザルト・メニュー・ストーリーシーン

**ゴール:** 残りの全シーンを実装してゲームループを完成させる。

### 作成ファイル

| ファイル | 内容 |
|---------|------|
| `scenes/ResultScene.scene` + `scripts/scene/ResultSceneController.ts` | BGM "bgm_result"、スコア計算（damagePoint*10 + tapCount*10 + burstCount*1000）、ランク更新・保存、統計表示、Selectに戻るボタン |
| `scenes/MenuScene.scene` + `scripts/scene/MenuSceneController.ts` | Info/Review/Credits/Backボタン。URLは `sys.openURL()` 使用 |
| `scenes/StoryScene.scene` + `scripts/scene/StorySceneController.ts` | ローカルJSONからストーリーデータ読込、RPG風テキスト表示、キャラ立ち絵切替 |
| `scenes/SelectStoryScene.scene` + `scripts/scene/SelectStorySceneController.ts` | エピソード一覧のスクロールメニュー（Creator標準 `ScrollView` 使用） |
| `scenes/LoadingScene.scene` + `scripts/scene/LoadingSceneController.ts` | テクスチャアトラスプリロード→SelectScene遷移（サーバー通信は削除） |
| `scripts/core/LabelAttributedBMFont.ts` | RPG風テキスト表示コンポーネント（一文字ずつ表示、タップでページ送り） |
| `assets/data/scenario.json` | ストーリーデータ（元のサーバーからの取得をローカルバンドルに変更） |

### 検証
- 完全ゲームループ: Title → Select → Battle → Result → Select
- ResultでスコアとランクがlocalStorageに保存され、Select画面に反映
- メニューのURLボタン動作
- ストーリーシーンのテキスト表示とページ送り

---

## Phase 7: ポリッシュ・シェーダーエフェクト・プラットフォームビルド

**ゴール:** グリッドエフェクトのシェーダー実装（任意）、オーディオ最適化、各プラットフォームビルドと動作確認。

### 任意: カスタムシェーダー

| シェーダー | 用途 | 概要 |
|-----------|------|------|
| `lens-distortion.effect` | 敵出現 | 球面レンズ歪みGLSL。uniform: center, radius, strength |
| `wave-distortion.effect` | 敵出現 | 正弦波UV変位GLSL。uniform: time, amplitude, frequency |
| `dissolve-up.effect` | 敵撃破 | 下から上へのディゾルブGLSL。uniform: progress |

### オーディオ最適化
- voice/.wavファイルを.mp3/.oggに変換（Web向け軽量化）
- LoadingSceneでバトル用オーディオをプリロード

### プラットフォームビルド

| プラットフォーム | ビルド方法 | 確認事項 |
|----------------|-----------|---------|
| **Web** | Cocos Creatorビルドパネル → "Web Mobile" | Chrome DevToolsモバイルエミュレータ、各ポートレート解像度 |
| **iOS** | ビルドパネル → "iOS" → Xcode | 署名設定、ポートレートロック、実機テスト |
| **Android** | ビルドパネル → "Android" | minSdkVersion設定、署名設定、実機テスト |

### 最終検証チェックリスト
- [ ] 全8シーンのロードと遷移
- [ ] タップ入力のレスポンス（元のゲームと同等の即応性）
- [ ] HP/BPバーの滑らかなアニメーション
- [ ] バーストメカニクス（BP 500到達→カットイン→2秒間ダメージ増加）
- [ ] BGM 5曲・SE 6種・ボイス36種の再生タイミング
- [ ] パーティクルエフェクト（タイトル画面）
- [ ] バトルタイマーのカウントダウン
- [ ] 敵撃破アニメーション→結果画面遷移
- [ ] スコア計算とデータ永続化
- [ ] 60FPS維持（全プラットフォーム）
- [ ] ポートレート固定
- [ ] Web/iOS/Androidビルド起動確認

---

## フェーズ依存関係

```
Phase 0 (プロジェクト作成・アセット)
  ↓
Phase 1 (コアシステム・定数)
  ↓
Phase 2 (サウンド・エフェクト・ファクトリ)
  ↓
Phase 3 (アクタークラス)
  ↓
Phase 4 (タイトル・セレクトシーン)
  ↓
Phase 5 (バトルシーン) ← 最大・最重要
  ↓
Phase 6 (リザルト・メニュー・ストーリー)
  ↓
Phase 7 (ポリッシュ・ビルド)
```

## リスクと対策

| リスク | 対策 |
|--------|------|
| パーティクルplist非互換 | Phase 0で早期検証。非互換ならパーティクルエディタで再作成 |
| BMFontの描画差異 | 視覚比較テスト。スケール係数の調整が必要な可能性 |
| タッチ入力遅延（連打ゲームのため致命的） | 実機での早期テスト。タッチ毎の重い処理を避ける |
| Web Audio遅延 | ネイティブビルド推奨。Webはプリロード徹底 |
| 連打時のtween競合 | 新tween開始前に既存tweenをstop |

## 参照すべき重要ファイル（元コード）

- `Classes/scene/BattleScene.cpp` — バトルループ全体（約855行、最も複雑）
- `Classes/core/Constant.h` — 全定数・列挙型・アセットマップ（272行）
- `Classes/factory/BattleActionCreator.cpp` — グリッドエフェクト含むアクション定義
- `Classes/resources/UserDataStore.cpp` — 永続データのJSON構造
- `Classes/scene/SelectScene.cpp` — シーンコントローラのパターン参照
