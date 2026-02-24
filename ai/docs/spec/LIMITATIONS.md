# LIMITATIONS — 制約・未実装・既知の問題

## 1. プラットフォーム固有の制約

### 1.1 NativeLauncher の Android 実装

- **状態**: iOS 実装（`.mm`）は存在するが、Android 側の `NativeLauncher` 実装が不完全な可能性がある
- **影響**: ツイート機能、URL オープン、App Store レビュー誘導が Android で動作しない可能性がある
- **根拠**: `Classes/tools/NativeLauncher.h` にヘッダ定義はあるが、JNI 経由の Android 実装ファイルが確認できない

### 1.2 Google Analytics の Android 実装

- **状態**: `GoogleAnalyticsTracker_JNI.h/.cpp` が存在するが、Java 側の `SocialActivity.java` に依存
- **根拠**: `Classes/tools/GoogleAnalyticsTracker_JNI.cpp` 行5, `proj.android/src/co/yuukiar/mikumo_burst2/SocialActivity.java`

### 1.3 Windows Phone 8 サポート

- **状態**: `proj.wp8-xaml/` にプロジェクトファイルは存在するが、プラットフォーム固有のネイティブ連携（AppC Cloud, Google Analytics, NativeLauncher）の WP8 実装は確認できない
- **影響**: ビルドは可能だが、外部サービス連携機能は利用不可と推測される

---

## 2. 未実装・未使用の機能

### 2.1 EnemyCharacter::getDamage()

- **状態**: `EnemyCharacter.h` に宣言があるが、実装が見つからない
- **内容**: `static int getDamage(int chainCount, EnemyCharacter* attacker, EnemyCharacter* defender)` — チェイン数を引数に取るダメージ計算メソッド
- **推測**: チェインコンボシステムの名残か、将来の拡張用に宣言されたものと推測される
- **根拠**: `Classes/actor/EnemyCharacter.h`, `Classes/actor/EnemyCharacter.cpp`（実装なし）

### 2.2 AppCCloudPlugin の課金機能

- **状態**: `AppCCloudPlugin` に課金（Purchase）関連のメソッドが実装されている
- **内容**: `getAllData()`, `getItemCount()`, `setItemCount()`, `openPurchaseView()` 等
- **Unknown**: ゲーム内でこれらの課金機能が実際に呼び出されているかは未確認
- **根拠**: `Classes/tools/AppCCloudPlugin.h` (Purchase クラス), `Classes/tools/AppCCloudPlugin.cpp` 行548-657

### 2.3 AppCCloudPlugin のリコネクト広告

- **状態**: `showReconnectBanner()`, `showReconnectInterstitial()` メソッドが存在
- **内容**: Android 専用のリコネクト広告表示機能
- **Unknown**: ゲーム内での使用状況は未確認
- **根拠**: `Classes/tools/AppCCloudPlugin.cpp`

### 2.4 マルチタッチ対応

- **状態**: `BattleScene` でマルチタッチリスナーのコードがコメントアウトされている
- **影響**: 現在はシングルタッチのみ対応。同時に複数の指でタップしても1タップとしてカウントされる
- **根拠**: `Classes/scene/BattleScene.cpp` 行544-562

---

## 3. 設計上の制約

### 3.1 SoundManager のメモリ管理

- **問題**: `BattleScene` 内で `SoundManager* soundManager = new SoundManager()` のように毎回 `new` でインスタンスを生成しているが、`delete` が呼ばれていない箇所が存在する
- **影響**: 軽微なメモリリークの可能性
- **根拠**: `Classes/scene/BattleScene.cpp` 行70, 286, 449 付近

### 3.2 CocosBuilder ファイルの共有

- **問題**: `StorySceneLoader` と `LoadingSceneLoader` が `BattleScene.ccbi` を読み込んでいる
- **影響**: UI レイアウトの不整合や、シーン固有の UI 要素が正しく表示されない可能性
- **根拠**: `Classes/scene/StorySceneLoader.cpp` 行9, `Classes/scene/LoadingSceneLoader.cpp` 行9

### 3.3 スコアの int 型制約

- **問題**: スコアが `int` 型で管理されており、上限を `LIMIT_SCORE = 2,000,000,000` で制限している
- **影響**: 32bit 符号付き整数の上限（2,147,483,647）に近い値で制限しているため、オーバーフロー防止策が必要
- **対策**: `ResultScene::saveData()` で加算前に上限チェックを実施
- **根拠**: `Classes/core/Constant.h` 行39, `Classes/scene/ResultScene.cpp` 行115-120

### 3.4 ランダム関数の使用

- **問題**: `arc4random()` を使用してランダム値を生成しているが、これは Apple プラットフォーム固有の関数
- **影響**: Windows/Linux ビルドでコンパイルエラーまたは動作不具合の可能性
- **根拠**: `Classes/scene/BattleScene.cpp`, `Classes/factory/BattleActionCreator.cpp`

---

## 4. 外部依存・SDK の制約

### 4.1 AppC Cloud SDK

- **制約**: AppC Cloud のサービス終了やSDK非互換により、リーダーボード・広告・課金機能が利用不可になる可能性がある
- **影響範囲**: リーダーボードスコア送信、広告表示、課金機能、リワード機能
- **条件**: `DefineParameters.h` が存在しない場合はダミー値にフォールバック
- **根拠**: `Classes/tools/AppCCloudPlugin.h/.cpp/.mm`, `Classes/core/Constant.h` 行225-240

### 4.2 Google Analytics（Universal Analytics）

- **制約**: トラッキング ID が `UA-` プレフィックス（Universal Analytics）であり、Google Analytics 4 (GA4) への移行が必要
- **影響**: UA プロパティは 2024年7月にデータ処理を停止済み
- **根拠**: `Classes/tools/GoogleAnalyticsTracker.mm` 行6

### 4.3 Twitter 連携

- **制約**: iOS の `TWTweetComposeViewController` は iOS 11 以降で非推奨
- **影響**: 最新の iOS では Twitter 連携ダイアログが表示されない可能性がある
- **フォールバック**: URL スキーム経由でのツイート（`NativeLauncher.mm` 行22-24）
- **根拠**: `Classes/tools/NativeLauncher.mm` 行9-27

### 4.4 Cocos2d-x v3.8

- **制約**: Cocos2d-x v3.8 は古いバージョンであり、最新の iOS/Android SDK との互換性に問題がある可能性
- **影響**: 最新デバイス・OS でのビルドやランタイムエラー
- **根拠**: `cocos2d/` ディレクトリ（Cocos2d-x v3.8 サブモジュール）

---

## 5. ゲームバランス上の制約

### 5.1 バトル時間の延長上限

- **制約**: バーストによるゲーム時間延長は最大 5 秒まで（`MAX_UP_GAME_TIME = 5`）
- **影響**: バースト発動可能回数に実質的な上限はないが、時間延長は最大 5 回目のバーストまで
- **根拠**: `Classes/core/Constant.h` 行30, `Classes/scene/BattleScene.cpp` 行430-435

### 5.2 敵HP のランク依存性

- **制約**: 敵HP はランクに比例して増加するが、プレイヤーのダメージ量は一定（通常10/バースト15）
- **影響**: 高ランクになるほど敵の撃破が困難になるが、タップ速度に上限があるため、一定ランク以上ではタイムアップが増える
- **計算例**:
  - ランク 100 の通常敵: HP ≈ 1400 → 通常タップのみで 140 回必要（10秒間で毎秒14タップ）
  - ランク 500 の通常敵: HP ≈ 3400 → 通常タップのみで 340 回必要（物理的に困難）
- **根拠**: `Classes/actor/EnemyCharacter.cpp` 行22-36, `Classes/core/Constant.h` 行31-36

### 5.3 ボスバトルのランク計算

- **制約**: ボスバトルのランクは全キャラクターのランク合計で決定される
- **影響**: 両キャラクターを均等に育成する必要があり、片方のキャラクターのみ育成するとボスの難易度が下がる
- **根拠**: `Classes/scene/SelectScene.cpp` 行272-279

---

## 6. Unknown（不明点）

### 6.1 ストーリーシステムの詳細

- **不明内容**: `StoryScene` のメッセージ進行ロジック、分岐の有無、シナリオデータの完全なフォーマット
- **根拠**: `Classes/scene/StoryScene.h/.cpp` — 内部実装の詳細調査が必要

### 6.2 `DefineParameters.h` の完全な内容

- **不明内容**: `DefineParameters.h` はローカル生成ファイル（gitignore 対象）であり、全ての定義項目と値が不明
- **根拠**: `Classes/core/Constant.h` で `#ifdef __APPC_MEDIA_KEY` で参照される

### 6.3 `APPC_SAVE_GAMERS_ON` マクロの定義箇所

- **不明内容**: `ResultScene` で参照される `APPC_SAVE_GAMERS_ON` がどこで定義されるか不明
- **影響**: リーダーボード保存機能の有効/無効条件
- **根拠**: `Classes/scene/ResultScene.cpp` 行128-144

### 6.4 Android ビルドの現状

- **不明内容**: `build_native.py` で使用する NDK のバージョン要件、および最新 NDK での互換性
- **根拠**: `proj.android/build_native.py`, `proj.android/jni/Application.mk`

### 6.5 背景画像のリスト

- **不明内容**: バトル背景として使用される 7 種の背景画像の完全なファイル名リスト
- **根拠**: `Classes/scene/BattleScene.cpp` 行144-160, `Classes/core/Constant.h` 行121-125

### 6.6 lib ディレクトリの用途

- **不明内容**: `lib/` ディレクトリは `.gitkeep` のみで空。追加ライブラリの配置予定があったかは不明
- **根拠**: `lib/.gitkeep`

### 6.7 シーンの ccbi 共有理由

- **不明内容**: `StorySceneLoader` と `LoadingSceneLoader` が `BattleScene.ccbi` を読み込んでいる理由（意図的なのかバグなのか）
- **根拠**: `Classes/scene/StorySceneLoader.cpp` 行9, `Classes/scene/LoadingSceneLoader.cpp` 行9
