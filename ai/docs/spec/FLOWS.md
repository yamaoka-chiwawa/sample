# FLOWS — ユースケース・画面遷移・処理フロー

## 1. 画面遷移図

### ユーザー視点

```
┌─────────────────┐
│  アプリ起動       │
└────────┬────────┘
         │
┌────────▼────────┐
│  ローディング画面  │  外部データダウンロード
└────────┬────────┘
         │
┌────────▼────────┐
│  タイトル画面     │  [START] ボタン
└────────┬────────┘
         │
┌────────▼──────────────────────────────────┐
│            キャラクター選択画面              │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐    │
│  │バトル│ │ボス  │ │ストーリー│ │メニュー│    │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘    │
│     │        │        │        │         │
└─────┼────────┼────────┼────────┼─────────┘
      │        │        │        │
      ▼        ▼        │        ▼
  ┌────────┐ ┌────────┐ │  ┌──────────────┐
  │通常バトル│ │ボスバトル│ │  │メニュー画面  │
  │ 画面    │ │ 画面   │ │  │・お知らせ     │
  └──┬─────┘ └──┬─────┘ │  │・レビュー     │
     │          │       │  │・クレジット    │
     ▼          ▼       │  └──────┬───────┘
  ┌──────────────┐      │         │
  │  結果画面     │      │         │
  │ [SELECT] btn │      │         │
  └──────┬───────┘      │         │
         │              │         │
         └──────────────┼─────────┘
                        │
                        ▼
              ┌───────────────────┐     ┌──────────────┐
              │ストーリー選択画面  │────▶│ストーリー画面  │
              └───────────────────┘     └──────────────┘
```

### 開発者視点

| 遷移元 | 遷移先 | トリガー | 実装箇所 |
|-------|-------|---------|---------|
| AppDelegate | LoadingScene | アプリ起動 | `AppDelegate.cpp` 行119 |
| LoadingScene | TitleScene | DL完了 | `LoadingScene.cpp` 行216-221 |
| LoadingScene | StoryScene | DL完了（初回） | `LoadingScene.cpp` 行226-241 |
| TitleScene | LoadingScene | START ボタン | `TitleScene.cpp` 行73-90 |
| SelectScene | BattleScene | バトルボタン | `SelectScene.cpp` 行238-263 |
| SelectScene | BattleScene | ボスボタン | `SelectScene.cpp` 行265-296 |
| SelectScene | SelectStoryScene | ストーリーボタン | `SelectScene.cpp` 行298-308 |
| SelectScene | MenuScene | メニューボタン | `SelectScene.cpp` 行322-332 |
| BattleScene | ResultScene | バトル終了 | `BattleScene.cpp` 行534-539 |
| ResultScene | SelectScene | SELECTボタン | `ResultScene.cpp` 行237-246 |
| MenuScene | SelectScene | 戻るボタン | `MenuScene.cpp` 行78-87 |

全遷移は `Director::getInstance()->replaceScene()` で行われる。

---

## 2. ユースケース: アプリ起動

### ユーザー視点

1. アプリを起動する
2. ローディング画面が表示され、「ロード中…」のメッセージが出る
3. 外部データのダウンロードが完了すると、タイトル画面またはストーリー画面に自動遷移する

### 開発者視点

**入力**: なし（アプリ起動イベント）

**処理**:
1. `AppDelegate::applicationDidFinishLaunching()` が呼ばれる
2. GLView・Director の初期化
3. 画面サイズ判定 → `GameManager::screenMode` 設定（SD/HD）
4. `SimpleAudioEngine` 初期化（エフェクト音量 1.0、BGM 音量 0.3）
5. テクスチャアトラス読み込み（`bg/bg.plist`）
6. `LoadingSceneLoader::createScene()` でローディング画面生成

**出力**: LoadingScene の表示

**状態遷移**:
```
AppDelegate → LoadingScene
LoadingProgress: PreStart → AppsLoading → ScenarioLoading → Complete
```

**例外**:
- ダウンロード失敗時: `JsonLoader::DownloadStatus::ResponseError` または `ResponseFailed` が設定される
- キャッシュが存在する場合はキャッシュから読み込み

関連コード: `Classes/AppDelegate.cpp` (行25-125), `Classes/scene/LoadingScene.cpp` (行22-241)

---

## 3. ユースケース: ローディング

### ユーザー視点

1. 「ロード中…」が表示される
2. 自動的に次の画面に遷移する

### 開発者視点

**入力**: なし（自動実行）

**処理**:
1. `LoadingScene::onNodeLoaded()` で初期化
2. `downloadAppsUpdate()` でアプリ情報を HTTP GET ダウンロード
3. `scheduleUpdate()` で `update()` を毎フレーム実行
4. `AppsInformation` のキャッシュ状態を確認
5. `checkAppsUpdate()` でバージョン比較
6. シナリオデータのダウンロード
7. 完了後、テクスチャアトラス追加読み込み → シーン遷移

**出力**: TitleScene または StoryScene への遷移

**状態**:
```cpp
enum LoadingProgress {
    PreStart = 0,      // 開始前
    AppsLoading,       // アプリ情報DL中
    ScenarioLoading,   // シナリオDL中
    Complete,          // 完了
};

enum AppsInfoCacheStatus {
    ExistCache = 0,    // キャッシュあり
    NoCache,           // キャッシュなし
};
```

関連コード: `Classes/scene/LoadingScene.h` (行18-23), `Classes/scene/LoadingScene.cpp` (行22-241)

---

## 4. ユースケース: キャラクター選択

### ユーザー視点

1. キャラクター選択画面でキャラクター（このは/あんず）を選ぶ
2. キャラクターの現在ランクと統計情報が表示される
3. 「バトル」ボタンで通常バトル、「ボス」ボタンでボスバトルを開始する
4. ストーリー、ランキング、メニューにもアクセスできる

### 開発者視点

**入力**: ユーザーのタップ操作

**処理**:

| 操作 | 処理 | GameManager への設定 |
|------|------|---------------------|
| キャラ切替 | `changeCharacter()` | `setCharaSelect(Conoha/Anzu)` |
| 通常バトル | `tappedBattleButton()` | `setBattleMode(BattleModeNormal)`, `setBattleRank(キャラランク)` |
| ボスバトル | `tappedBossButton()` | `setBattleMode(BattleModeBoss)`, `setBattleRank(合計ランク)` |

**出力**: BattleScene への遷移（GameManager に状態がセットされた状態で）

**状態**: `GameManager` に以下が設定される
- `charaSelect`: 選択キャラクター
- `battleMode`: バトルモード
- `battleRank`: バトル難度ランク

関連コード: `Classes/scene/SelectScene.cpp` (行84-332)

---

## 5. ユースケース: バトル（メインゲームループ）

### ユーザー視点

1. 「BATTLE START!」が表示され、バトルが開始される
2. 制限時間 10 秒のカウントダウンが始まる
3. 画面をタップすると敵にダメージを与える
4. タップするとバーストゲージ（BP）が溜まる
5. BP が満タンになるとバーストが発動し、カットインアニメーションが表示される
6. バースト中はダメージが増加し、制限時間が 1 秒延長される
7. 敵の HP が 0 になるか、制限時間が 0 になるとバトル終了
8. 結果画面に遷移する

### 開発者視点

**入力**: タッチイベント（シングルタッチ）

**処理フロー**:

```
BattleScene::init()
  ├─ 背景ランダム選択（7種）
  ├─ プレイヤー情報初期化（PlayerBattleInfo::create()）
  ├─ 敵キャラ初期化
  │   ├─ 通常: EnemyNormalCharacter::create()
  │   └─ ボス: EnemyBossCharacter::create()
  ├─ ステータスUI（HPバー, BPバー, タイムラベル）設定
  ├─ BGM再生（通常: bgm_battle / ボス: bgm_battle_boss）
  ├─ SE全プリロード
  └─ "BATTLE START!" アニメーション → setupGame()

setupGame()
  ├─ EffectManager初期化
  ├─ updateBySchedule() を1秒毎にスケジュール
  ├─ update() をフレーム毎にスケジュール
  └─ タッチイベントリスナー登録

onTouchBegan()（タップ毎）
  ├─ ゲーム終了/カットイン中なら無視
  ├─ ダメージ計算（通常: 10 / バースト: 15）
  ├─ 敵HP減少 → HPバー更新
  ├─ タップカウント増加
  ├─ BP増加（10 + floor(rank/5)）
  ├─ エフェクト・SE再生
  └─ ダメージテキスト表示（"TAP!" / "BURST!!"）

update()（フレーム毎）
  ├─ BP == 500 → バースト発動判定
  │   ├─ 初回: カットインアニメーション → startBurstTime()
  │   └─ 継続中: startBurstTime() 直接呼び出し
  └─ 敵HP == 0 → 敵撃破処理

updateBySchedule()（1秒毎）
  ├─ gameTime--
  ├─ burstTime > 0 なら burstTime--
  ├─ gameTime <= 0 → endBattle()
  └─ UIラベル更新

endBattle()
  ├─ スケジュール停止
  ├─ GameManager にバトル結果保存
  ├─ BGM停止
  └─ ResultScene へ遷移
```

**出力**: GameManager に以下が保存され、ResultScene へ遷移
- `battleDamagePoint`: 与えたダメージ（敵MaxHP - 敵現HP）
- `tapCount`: タップ回数
- `burstCount`: バースト回数

**状態フラグ**:

| フラグ | 型 | 説明 |
|-------|-----|------|
| `gameEndFlg` | bool | ゲーム終了状態 |
| `burstCutInFlg` | bool | カットインアニメーション中 |
| `gameTime` | int | 残り時間（秒） |
| `burstTime` | int | バースト残り時間（秒） |
| `upGameTime` | int | バーストによる累積延長時間 |

関連コード: `Classes/scene/BattleScene.cpp` (行47-682), `Classes/factory/BattleActionCreator.cpp` (行1-134)

---

## 6. ユースケース: バースト発動

### ユーザー視点

1. タップを繰り返すと画面下部のバーストゲージが溜まる
2. ゲージが満タンになるとキャラクターのカットインが表示される
3. バースト中は攻撃エフェクトが変化し、ダメージが増加する
4. バーストは 2 秒間持続し、制限時間が 1 秒延長される
5. バーストは複数回発動可能（ただし時間延長は最大 5 秒まで）

### 開発者視点

**入力**: BP ゲージが MAX_PLAYER_BP (500) に到達

**処理**:

```
BP == 500 を検知（update() 内、フレーム毎）
  ├─ burstTime == 0（初回バースト）
  │   ├─ burstCutInFlg = true（タップ入力無効化）
  │   ├─ ボイス再生（BurstAttack ボイス）
  │   ├─ カットイン画像選択
  │   │   ├─ 通常バトル: burstCount % 2 で2パターン循環
  │   │   └─ ボスバトル: burstCount % 3 で3パターン循環
  │   └─ BattleActionCreator::burstCutIn() 実行
  │       ├─ 拡大アニメーション（0.5秒: scale 0.2→1）
  │       ├─ ベジェ曲線移動（0.5秒）
  │       ├─ 待機（0.5秒）
  │       ├─ 消滅（0.3秒: scale 1→4 + フェードアウト）
  │       └─ コールバック → startBurstTime()
  │
  └─ burstTime > 0（バースト中に再度満タン）
      └─ startBurstTime() 直接呼び出し

startBurstTime()
  ├─ burstCount++
  ├─ BP = 0（ゲージリセット）
  ├─ burstTime = MAX_BURST_TIME (2秒)
  ├─ ゲーム時間延長（upGameTime < 5 の場合のみ）
  │   ├─ gameTime += 1
  │   └─ upGameTime += 1
  └─ burstCutInFlg = false
```

**出力**: バースト状態の開始（2秒間、ダメージ1.5倍）

**状態変化**:
- `burstTime`: 0 → 2（毎秒デクリメント）
- `bp`: 500 → 0
- `burstCount`: +1
- `gameTime`: +1（上限あり）

関連コード: `Classes/scene/BattleScene.cpp` (行327-443), `Classes/factory/BattleActionCreator.cpp` (行42-85)

---

## 7. ユースケース: バトル結果表示・保存

### ユーザー視点

1. バトル終了後、結果画面が表示される
2. スコア、タップ回数、バースト回数、ランクが表示される
3. 通常バトルではキャラクターのランクが 1 上がる
4. 「SELECT」ボタンでキャラクター選択画面に戻る
5. ツイートボタンで結果をツイートできる

### 開発者視点

**入力**: GameManager に保存されたバトル結果

**処理**:

スコア計算:
```
score = battleDamagePoint × 10 + tapCount × 10 + burstCount × 1000
```

ローカル保存（`UserDataStore` 経由）:

| 保存項目 | 処理 |
|---------|------|
| バトル回数 | +1 |
| キャラランク | +1（通常バトルのみ、上限 999） |
| トータルランク | 全キャラランク合計を再計算 |
| トータルタップ | 累積加算 |
| トータルバースト | 累積加算 |
| トータルスコア | 累積加算（上限 2,000,000,000） |

クラウド保存（`AppCCloudPlugin::Gamers` 経由、`APPC_SAVE_GAMERS_ON` 定義時のみ）:
- 7 種類のリーダーボードにスコア送信

**出力**: 保存完了、ResultScene の表示

関連コード: `Classes/scene/ResultScene.cpp` (行52-246)

---

## 8. ユースケース: ストーリー閲覧

### ユーザー視点

1. キャラクター選択画面で「ストーリー」ボタンをタップ
2. ストーリー選択画面でエピソードを選ぶ
3. キャラクターの立ち絵と会話テキストが表示される
4. 戻るボタンでキャラクター選択画面に戻る

### 開発者視点

**入力**: ストーリーボタンのタップ、ストーリーID の選択

**処理**:
1. `SelectScene::tappedSelectStoryButton()` → `SelectStorySceneLoader::createScene()`
2. `SelectStoryScene::onNodeLoaded()` でスクロールメニュー構築
3. シナリオキャッシュ（`AppsInformation`）からストーリーリストを取得
4. タップでストーリー表示（`StoryScene`）

**出力**: ストーリー画面の表示

**Unknown**:
- ストーリーの詳細な進行ロジック（メッセージ送り、分岐等）の実装詳細は `StoryScene.cpp` の内部実装に依存
- シナリオデータの JSON スキーマの完全な仕様

関連コード: `Classes/scene/SelectStoryScene.cpp` (行53-68以降), `Classes/scene/StoryScene.cpp`, `Classes/resources/AppsInformation.cpp` (行116-150)

---

## 9. ユースケース: ソーシャル共有（ツイート）

### ユーザー視点

1. 結果画面で「ツイート」ボタンをタップ
2. ツイート作成画面が開く
3. バトル結果（キャラ名、ランク、タップ数、バースト数、スコア）が自動入力される

### 開発者視点

**入力**: ツイートボタンのタップ

**処理**:
1. `ResultScene::tappedSocialButton()` でツイートテンプレートを構築
2. `NativeLauncher::openTweetDialog()` を呼び出し

ツイートテンプレート:
```
{キャラクター名}【ランク {rank}｜タップ {tap} 回｜バースト {burst} 回｜スコア {score} pt】
http://yuukiar.co/apps/mikumo-burst/ #みくもバースト! #マスコットアプリ文化祭
```

**出力**: OS のツイート作成画面表示

**プラットフォーム別実装**:
- iOS: `TWTweetComposeViewController` → 失敗時は URL スキーム
- Android: Unknown（JNI 経由と推測）

関連コード: `Classes/scene/ResultScene.cpp` (行211-235), `Classes/tools/NativeLauncher.mm` (行9-27), `Classes/core/Constant.h` (行266-268)

---

## 10. 敵HP計算フロー

### 開発者視点

```
敵生成時（EnemyCharacter::createWithImage()）

通常敵:
  hp = DEFAULT_ENEMY_HP (900)
     + random(0-9) × 10        // ランダム要素: 0〜90
     + floor(battleRank/10) × 50  // ランク補正

ボス敵:
  hp = DEFAULT_ENEMY_BOSS_HP (10000)
     + floor(battleRank/10) × 50  // ランク補正

maxHp = hp （初期値を保持）
```

**例**:
- ランク 1 の通常敵: 900 + 0〜90 + 0 = 900〜990
- ランク 50 の通常敵: 900 + 0〜90 + 250 = 1150〜1240
- ランク 100 のボス: 10000 + 500 = 10500

関連コード: `Classes/actor/EnemyCharacter.cpp` (行20-46)

---

## 11. BP ゲージ蓄積フロー

### 開発者視点

```
タップ時（onTouchBegan → PlayerBattleInfo::upBpGauge()）

BP増加量 = BP_INCREMENT (10) + floor(rank / 5)

例:
  ランク 1: 10 + 0 = 10 per tap → 50タップで満タン
  ランク 5: 10 + 1 = 11 per tap → 46タップで満タン
  ランク 10: 10 + 2 = 12 per tap → 42タップで満タン
  ランク 50: 10 + 10 = 20 per tap → 25タップで満タン

満タン条件: bp >= MAX_PLAYER_BP (500)
  → バースト発動
  → bp = 0 にリセット
```

関連コード: `Classes/actor/PlayerBattleInfo.cpp` (行84-87), `Classes/scene/BattleScene.cpp` (行656-661)
