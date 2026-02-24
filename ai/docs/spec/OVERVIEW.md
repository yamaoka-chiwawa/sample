# OVERVIEW — Mikumo Burst Remake 概要仕様書

## 1. プロジェクト概要

### ユーザー視点

Mikumo Burst（みくもバースト!）は、キャラクター「このは」と「あんず」を操作して敵を倒すタップアクション型バトルゲームである。

- **ジャンル**: タップアクション / バトルゲーム
- **操作方法**: 画面タップで攻撃
- **対応プラットフォーム**: iOS, Android, macOS, Windows, Linux
- **言語**: 日本語（UI・テキスト）

プレイヤーは制限時間 10 秒の中で画面をタップし、敵にダメージを与えてスコアを稼ぐ。タップでバーストゲージ（BP）が蓄積し、ゲージが満タンになると「バースト」が発動してダメージが増加する。

### 開発者視点

- **フレームワーク**: Cocos2d-x v3.8
- **言語**: C++11（メイン）、Objective-C++（iOS ネイティブ連携）、Java（Android ネイティブ連携）
- **ビルドシステム**: Xcode（iOS/macOS）、NDK + Ant（Android）、CMake（Linux）、Visual Studio（Windows）
- **外部SDK**: AppC Cloud（広告・リーダーボード・課金）、Google Analytics
- **デザインツール**: CocosBuilder（UI レイアウト定義 `.ccbi`）

---

## 2. ゲームの全体像

### ユーザー視点

```
アプリ起動 → ローディング → タイトル画面
  → キャラクター選択画面
    → 通常バトル or ボスバトル
    → ストーリー閲覧
    → ランキング確認
    → メニュー（お知らせ・レビュー・クレジット）
  → バトル画面（10秒間のタップバトル）
  → 結果画面（スコア・ランク表示）
  → キャラクター選択画面（ループ）
```

### 開発者視点

```
AppDelegate::applicationDidFinishLaunching()
  → LoadingScene（外部データDL）
    → TitleScene / StoryScene
      → SelectScene（キャラ・モード選択）
        → BattleScene（バトル本体）
          → ResultScene（結果・保存）
            → SelectScene（ループ）
```

全シーンは CocosBuilder の `.ccbi` ファイルから UI を読み込む Scene/SceneLoader パターンで実装されている。シーン間のデータ受け渡しは `GameManager` シングルトンを経由する。

---

## 3. プレイアブルキャラクター

### ユーザー視点

| キャラクター | 説明 |
|------------|------|
| このは（Conoha） | メインキャラクター。通常バトルで使用可能 |
| あんず（Anzu） | サブキャラクター。通常バトルで使用可能 |

- 通常バトルではどちらか一方を選択して戦う
- ボスバトルでは両キャラクターが協力して戦う（カットインが交互に表示）

### 開発者視点

キャラクター選択は `Constant::CharaSelect` enum で管理される。

```cpp
enum CharaSelect {
    Conoha = 0,    // このは
    Anzu = 1,      // あんず
    VsBoss = 2,    // ボスバトル（内部識別用）
};
```

各キャラクターには以下のアセットが紐づく：
- 立ち絵（選択画面用、バトル用、ストーリー用）
- ボイス（選択時、準備完了、通常攻撃、バースト攻撃、バトル終了、敵撃破）
- アイコン画像
- カットイン画像（3種）

関連コード: `Classes/core/Constant.h` (行48-68, 行160-206)

---

## 4. バトルモード

### ユーザー視点

| モード | 説明 | ランクアップ |
|-------|------|-------------|
| 通常バトル | 選択したキャラで通常の敵と戦う | あり（バトル毎に +1） |
| ボスバトル | 両キャラの合計ランクで強力なボスと戦う | なし |

### 開発者視点

```cpp
enum BattleMode {
    BattleModeNormal,  // 通常バトル
    BattleModeBoss,    // ボスバトル
};
```

- 通常バトル: `SelectScene` でキャラ別ランクを `battleRank` に設定
- ボスバトル: 全キャラクターのランク合計を `battleRank` に設定
- ランクアップは通常バトルのみ（`ResultScene::saveData()` で制御）

関連コード: `Classes/core/GameManager.h` (行8-11), `Classes/scene/SelectScene.cpp` (行238-296), `Classes/scene/ResultScene.cpp` (行83-126)

---

## 5. 主要なゲームパラメータ

| パラメータ | 値 | 説明 |
|-----------|-----|------|
| GAME_TIME | 10 | バトル制限時間（秒） |
| MAX_UP_GAME_TIME | 5 | バースト時間延長の最大累積値（秒） |
| DEFAULT_ENEMY_HP | 900 | 通常敵の基本HP |
| DEFAULT_ENEMY_BOSS_HP | 10000 | ボス敵の基本HP |
| BASE_DAMAGE_NORMAL | 10 | 通常タップのダメージ |
| BASE_DAMAGE_BURST | 15 | バースト中タップのダメージ |
| MAX_PLAYER_BP | 500 | BPゲージ最大値 |
| BP_INCREMENT | 10 | タップ毎のBP増加基本量 |
| MAX_BURST_TIME | 2 | バースト継続時間（秒） |
| BURST_GAME_TIME_INCREMENT | 1 | バースト1回あたりのゲーム時間延長（秒） |
| LIMIT_RANK | 999 | キャラクターランク上限 |
| LIMIT_SCORE | 2,000,000,000 | トータルスコア上限 |

関連コード: `Classes/core/Constant.h` (行29-44)

---

## 6. アーキテクチャ概要

### レイヤー構造

```
┌──────────────────────────────────────────────┐
│  scene/          — シーン（画面）管理          │
│  (BattleScene, SelectScene, ResultScene, ...) │
├──────────────────────────────────────────────┤
│  core/           — コアロジック・ゲーム状態     │
│  (GameManager, Constant, UI部品)              │
├──────────────────────────────────────────────┤
│  actor/          — ゲームエンティティ           │
│  (PlayerBattleInfo, EnemyCharacter, ...)      │
├──────────────────────────────────────────────┤
│  factory/        — オブジェクト生成             │
│  (CharacterCreator, TextCreator, ...)         │
├──────────────────────────────────────────────┤
│  resources/      — データ・リソース管理         │
│  (UserDataStore, SoundManager, EffectManager) │
├──────────────────────────────────────────────┤
│  tools/          — プラットフォーム連携          │
│  (AppCCloudPlugin, GoogleAnalytics, ...)      │
├──────────────────────────────────────────────┤
│  Cocos2d-x v3.8  — フレームワーク              │
└──────────────────────────────────────────────┘
```

### 主要な設計パターン

| パターン | 適用箇所 | 説明 |
|---------|---------|------|
| シングルトン | GameManager, SoundManager, EffectManager, UserDataStore | `::getInstance()` でグローバルアクセス |
| Scene/Loader | 全シーンクラス | CocosBuilder 統合。各シーンに `*SceneLoader` が対応 |
| ファクトリー | CharacterCreator, TextCreator, BattleActionCreator | オブジェクト生成の集約 |
| テンプレートメソッド | EnemyCharacter.createWithImage() | 基底クラスで生成処理を定義、サブクラスで属性を設定 |
| create_func テンプレート | 各 Cocos2d-x 派生クラス | `new` → `init()` → `autorelease()` のボイラープレート自動化 |

関連コード: `Classes/core/Constant.h` (行11-24: create_func)

---

## 7. 解像度・アセット管理

### ユーザー視点

デバイスの画面解像度に応じて、適切な画質のアセットが自動選択される。

### 開発者視点

| モード | 解像度 | アセットパス | 対象デバイス |
|-------|--------|-------------|-------------|
| SD | 320x480 | `resources-iphone/` | iPhone 3GS 等 |
| HD | 640x960 | `resources-iphonehd/` | iPhone 5 以降 |

`AppDelegate::applicationDidFinishLaunching()` で画面サイズを判定し、`GameManager::screenMode` を設定する。

```cpp
if (screenSize.height > 480) {
    GameManager::getInstance()->screenMode = ScreenModeHd;
} else {
    GameManager::getInstance()->screenMode = ScreenModeSd;
}
```

関連コード: `Classes/AppDelegate.cpp` (行45-69)

---

## 8. ファイル構成概要

```
mikumo-burst-remake/
├── Classes/              # ゲームソースコード（84ファイル）
│   ├── actor/           # ゲームエンティティ（8ファイル）
│   ├── core/            # コアロジック（18ファイル）
│   ├── factory/         # ファクトリー（6ファイル）
│   ├── resources/       # リソース管理（12ファイル）
│   ├── scene/           # シーン（32ファイル）
│   ├── tools/           # プラットフォーム連携（8ファイル）
│   └── AppDelegate.*    # エントリーポイント
├── Resources/            # ゲームアセット（141ファイル）
│   ├── font/            # ビットマップフォント
│   ├── sound/           # BGM・SE（MP3）
│   ├── voice/           # キャラクターボイス（WAV）
│   ├── resources-iphone/    # SD解像度アセット
│   ├── resources-iphonehd/  # HD解像度アセット
│   └── *.ccbi           # CocosBuilder UI定義
├── proj.ios_mac/         # iOS/macOS Xcodeプロジェクト
├── proj.android/         # Android プロジェクト
├── proj.win32/           # Windows プロジェクト
├── proj.linux/           # Linux プロジェクト
├── cocos2d/              # Cocos2d-x v3.8 フレームワーク
└── docs/                 # Doxygen設定
```

関連コード: プロジェクトルートディレクトリ
