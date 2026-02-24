# CONFIG_AND_ENV — 設定値・環境変数・ビルド構成

## 1. ビルド構成

### ユーザー視点

本ゲームは複数のプラットフォームでビルド・実行が可能である。

| プラットフォーム | ビルド方法 |
|----------------|----------|
| iOS / macOS | Xcode でプロジェクトを開いてビルド |
| Android | NDK ビルドスクリプトを実行 |
| Linux | CMake でビルド |
| Windows | Visual Studio でソリューションを開いてビルド |

### 開発者視点

#### iOS / macOS

- **プロジェクトファイル**: `proj.ios_mac/mikumo-burst.xcodeproj`
- **IDE**: Xcode
- **同梱SDK**:
  - AppC Cloud SDK（`proj.ios_mac/appc_cloud_ios_xcode_6/`）
  - Google Analytics SDK（`proj.ios_mac/GoogleAnalyticsServicesiOS/`）
- **テスト**: `proj.ios_mac/XCTests/`

#### Android

- **ビルドコマンド**: `python proj.android/build_native.py`
- **前提条件**: `NDK_ROOT` 環境変数の設定が必須
- **ビルドシステム**: NDK (C++) + Ant (Java)
- **主要ファイル**:
  - `proj.android/jni/Android.mk` — NDK ビルド定義
  - `proj.android/jni/Application.mk` — NDK アプリケーション設定
  - `proj.android/jni/hellocpp/main.cpp` — NDK エントリーポイント
  - `proj.android/AndroidManifest.xml` — Android マニフェスト
  - `proj.android/build.xml`, `build-cfg.json` — Ant ビルド設定
  - `proj.android/proguard-project.txt` — ProGuard 設定
- **Java ソース**:
  - `proj.android/src/co/yuukiar/mikumo_burst2/App.java` — メイン Activity
  - `proj.android/src/co/yuukiar/mikumo_burst2/SocialActivity.java` — SNS連携
  - `proj.android/src/net/app_c/cloud/plugin/c2dx/AppCCloudPlugin.java` — AppC Cloud JNI
- **リソース**: `proj.android/res/` （drawable-ldpi〜xxxhdpi, values, values-ja）

#### Linux / CMake

```bash
cmake . -DUSE_CHIPMUNK=ON -DDEBUG_MODE=ON
make MyGame
```

- **CMake オプション**:
  - `USE_CHIPMUNK`: Chipmunk 物理エンジン有効化
  - `USE_BOX2D`: Box2D 物理エンジン有効化
  - `DEBUG_MODE`: デバッグモード有効化
- **対応コンパイラ**: MSVC, GCC, Clang

#### Windows

- **ソリューション**: `proj.win32/mikumo-burst.sln`
- **IDE**: Visual Studio
- **エントリーポイント**: `proj.win32/main.cpp`

#### Windows Phone 8

- **ソリューション**: `proj.wp8-xaml/mikumo-burst.sln`

関連コード: `CMakeLists.txt`, 各 `proj.*` ディレクトリ

---

## 2. シークレット・認証情報

### 開発者視点

以下のファイルはリポジトリに含まれず（.gitignore 対象）、ローカルで作成が必要。

#### DefineParameters.h（C++）

**パス**: `Classes/core/DefineParameters.h`

```cpp
#define __APPC_MEDIA_KEY          "..."    // AppC Cloud メディアキー
#define __LEADERBOARD_BATTLE_COUNT  1      // リーダーボードID: バトル回数
#define __LEADERBOARD_TOTAL_RANK    2      // リーダーボードID: トータルランク
#define __LEADERBOARD_TOTAL_TAP     3      // リーダーボードID: トータルタップ
#define __LEADERBOARD_TOTAL_SCORE   4      // リーダーボードID: トータルスコア
#define __LEADERBOARD_TOTAL_BURST   5      // リーダーボードID: トータルバースト
#define __LEADERBOARD_RANK_CONOHA   6      // リーダーボードID: このはランク
#define __LEADERBOARD_RANK_ANZU     7      // リーダーボードID: あんずランク
#define __SHEET_URL_APPS            "..."  // アプリ情報シートURL
#define __SHEET_URL_STORY           "..."  // シナリオ情報シートURL
```

`Constant.h` で `#ifdef __APPC_MEDIA_KEY` による存在チェックを行い、未定義時はダミー値にフォールバックする。

#### defineParameters.xml（Android）

**パス**: `proj.android/res/values/defineParameters.xml`

Android 側の API キー・設定値を定義する XML ファイル。

#### ant.properties（Android）

**パス**: `proj.android/ant.properties`

Android 署名設定（キーストアパス、パスワード等）を含む。

関連コード: `Classes/core/Constant.h` (行225-240)

---

## 3. ハードコードされた設定値

### 3.1 Google Analytics

| 設定項目 | 値 | 定義箇所 |
|---------|-----|---------|
| トラッキング ID | `UA-34476431-8` | `GoogleAnalyticsTracker.mm` 行6 |
| ディスパッチ間隔 | 20 秒 | `GoogleAnalyticsTracker.mm` 行14 |
| ログレベル | VERBOSE | `GoogleAnalyticsTracker.mm` 行17 |
| 未捕捉例外自動送信 | 有効 | `GoogleAnalyticsTracker.mm` 行11 |

### 3.2 App Store

| 設定項目 | 値 | 定義箇所 |
|---------|-----|---------|
| App ID | `950881439` | `NativeLauncher.mm` 行35 |
| URL スキーム | `itms-apps://itunes.apple.com/app/id950881439` | `NativeLauncher.mm` 行35 |

### 3.3 Android JNI

| 設定項目 | 値 | 定義箇所 |
|---------|-----|---------|
| AppCCloud Java クラス | `net/app_c/cloud/plugin/c2dx/AppCCloudPlugin` | `AppCCloudPlugin.cpp` 行16 |
| Analytics Java クラス | `co/yuukiar/mikumo_burst2/SocialActivity` | `GoogleAnalyticsTracker_JNI.cpp` 行5 |

### 3.4 アプリ情報

| 設定項目 | 値 | 定義箇所 |
|---------|-----|---------|
| ツイートURL | `http://yuukiar.co/apps/mikumo-burst/` | `Constant.h` 行268 |
| ハッシュタグ | `#みくもバースト! #マスコットアプリ文化祭` | `Constant.h` 行268 |

関連コード: `Classes/tools/` 配下

---

## 4. アプリケーション初期化設定

### 開発者視点

`AppDelegate::applicationDidFinishLaunching()` で行われる初期設定:

| 設定項目 | 値 | 定義箇所 |
|---------|-----|---------|
| FPS | 60 | `AppDelegate.cpp` |
| エフェクト音量 | 1.0 | `AppDelegate.cpp` 行95-97 |
| BGM 音量 | 0.3 | `AppDelegate.cpp` 行95-97 |
| デザイン解像度 | 320×480（ポートレート） | `AppDelegate.cpp` |
| 初期テクスチャ | `bg/bg.plist` | `AppDelegate.cpp` 行100-101 |

### 画面モード判定

```cpp
// iOS
if (screenSize.height == 2208) {
    screenMode = ScreenModeHd;     // iPhone 6 Plus
} else if (screenSize.height > 480) {
    screenMode = ScreenModeHd;     // Retina
} else {
    screenMode = ScreenModeSd;     // 非Retina
}

// Android / その他
if (screenSize.height > 480) {
    screenMode = ScreenModeHd;
} else {
    screenMode = ScreenModeSd;
}
```

関連コード: `Classes/AppDelegate.cpp` (行25-125)

---

## 5. GameManager 初期値

`GameManager::initialize()` で設定される初期値:

| 属性 | 初期値 | 定義箇所 |
|------|--------|---------|
| `charaSelect` | `Constant::Conoha` | `GameManager.cpp` 行25 |
| `battleRank` | 2 | `GameManager.cpp` 行27 |
| `battleDamagePoint` | 0 | `GameManager.cpp` 行28 |
| `tapCount` | 0 | `GameManager.cpp` 行29 |
| `burstCount` | 0 | `GameManager.cpp` 行30 |

関連コード: `Classes/core/GameManager.cpp` (行25-32)

---

## 6. 永続データ保存（UserDataStore）

### 保存方式

| プラットフォーム | バックエンド | 保存場所 |
|----------------|------------|---------|
| iOS | `NSUserDefaults` | `~/Library/Preferences/` |
| Android | SharedPreferences | `/data/data/{package_name}/shared_prefs/` |

### 保存項目

| キー | 型 | 初期値 | 説明 |
|------|-----|--------|------|
| `DATA_STORED` | bool | false | データストア初期化フラグ |
| `BATTLE_COUNT` | int | 0 | バトル実施回数 |
| `TOTAL_RANK` | int | 0 | トータルランク |
| `RANK_LIST` | JSON | `[{"conoha":"1","anzu":"1"}]` | キャラクター別ランク |
| `TOTAL_SCORE` | int | 0 | 累計スコア |
| `TOTAL_TAP` | int | 0 | 累計タップ数 |
| `TOTAL_BURST` | int | 0 | 累計バースト回数 |

### JSON シリアライズ

`RANK_LIST` は picojson ライブラリで JSON 文字列として保存される。

```cpp
// 保存（UserDataStore.cpp 行91-104）
picojson::array arr;
for (auto& map : rankList) {
    picojson::object obj;
    for (auto& kv : map) {
        obj[kv.first] = picojson::value(kv.second);
    }
    arr.push_back(picojson::value(obj));
}
std::string jsonStr = picojson::value(arr).serialize();
userDefault->setStringForKey(key, jsonStr);
userDefault->flush();
```

関連コード: `Classes/resources/UserDataStore.h/.cpp`, `Classes/core/Constant.h` (行253-264)

---

## 7. 外部通信先

| 用途 | URL / エンドポイント | 通信方法 | 定義箇所 |
|------|---------------------|---------|---------|
| アプリ情報 | `__SHEET_URL_APPS`（DefineParameters.h で定義） | HTTP GET | `AppsInformation.cpp` 行29 |
| シナリオ情報 | `__SHEET_URL_STORY`（DefineParameters.h で定義） | HTTP GET | `AppsInformation.cpp` 行35 |
| リーダーボード | AppC Cloud SDK 経由 | ネイティブ API | `AppCCloudPlugin.h/.cpp/.mm` |
| Google Analytics | Google Analytics SDK 経由 | HTTP（SDK内部） | `GoogleAnalyticsTracker.mm` |
| ツイート | Twitter API / URL スキーム | ネイティブ API | `NativeLauncher.mm` |
| App Store | `itms-apps://` スキーム | URL スキーム | `NativeLauncher.mm` 行35 |

---

## 8. キャッシュ管理

### ファイルキャッシュ

| キャッシュキー | ファイル名 | 内容 | 定義箇所 |
|-------------|----------|------|---------|
| アプリ情報 | `00_apps` | アプリバージョン情報 JSON | `Constant.h` 行213 |
| シナリオ情報 | `10_scenario` | シナリオリスト JSON | `Constant.h` 行214 |

**保存場所**: `FileUtils::getInstance()->getWritablePath() + {filename}`
- iOS: `<App Sandbox>/Documents/` または `<App Sandbox>/Library/Caches/`
- Android: `/data/data/{package_name}/files/`

### アプリ情報 JSON スキーマ

```json
{
  "apps": [
    {
      "device": "ios",
      "version": "1.0.0",
      "updateVersionDate": "2015-01-01 00:00:00",
      "updateSheetDate": "2015-01-01 00:00:00"
    }
  ]
}
```

### シナリオ情報 JSON スキーマ

```json
{
  "scenario": [
    {
      "id": 1,
      "sheet_name": "story_01",
      "title": "ストーリータイトル",
      "release_date": "2015-01-01"
    }
  ]
}
```

関連コード: `Classes/resources/AppsInformation.cpp` (行116-150), `Classes/resources/DownloadCacheManager.cpp` (行42-44)

---

## 9. Doxygen 設定

- **設定ファイル**: `docs/doxygen.config`
- **実行コマンド**: `doxygen docs/doxygen.config`
- **カスタマイズ**:
  - `docs/customdoxygen.css` — カスタム CSS
  - `docs/header.html`, `docs/footer.html` — HTML テンプレート
  - `docs/doxy-boot.js` — Bootstrap スタイル用 JS

関連コード: `docs/` ディレクトリ

---

## 10. Cocos プロジェクト設定

**ファイル**: `.cocos-project.json`

Cocos2d コンソールツール用の設定ファイル。プロジェクトのメタデータを管理する。

関連コード: `.cocos-project.json`

---

## 11. 条件付きコンパイル

| マクロ | 用途 | 定義箇所 |
|--------|------|---------|
| `__APPC_MEDIA_KEY` | AppC Cloud SDK の有効化判定 | `DefineParameters.h`（ローカル生成） |
| `APPC_SAVE_GAMERS_ON` | リーダーボード保存の有効/無効 | Unknown（コード中で参照） |
| `DEBUG_MODE` | デバッグモード | CMake オプション |
| `USE_CHIPMUNK` | Chipmunk 物理エンジン | CMake オプション |
| `USE_BOX2D` | Box2D 物理エンジン | CMake オプション |

関連コード: `CMakeLists.txt`, `Classes/core/Constant.h`
