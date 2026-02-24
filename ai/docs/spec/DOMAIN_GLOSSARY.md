# DOMAIN_GLOSSARY — ドメイン用語集

## 1. ゲーム用語

### ユーザー視点

| 用語 | 説明 |
|------|------|
| **バースト（Burst）** | バーストゲージが満タンになると発動する強化状態。2秒間ダメージが1.5倍になり、制限時間が1秒延長される |
| **BP（バーストパワー）** | バーストゲージの値。タップするごとに蓄積し、500で満タン |
| **ランク（Rank）** | キャラクターの成長度。通常バトルを1回行うごとに1上昇（上限999） |
| **スコア（Score）** | バトルの成績。ダメージ×10 + タップ数×10 + バースト回数×1000 で計算 |
| **通常バトル** | 選択したキャラクターで通常の敵と戦うモード |
| **ボスバトル** | 両キャラクターの合計ランクで強力なボスと戦うモード |
| **カットイン** | バースト発動時にキャラクターの立ち絵が大きく表示される演出 |
| **ゲームタイム** | バトルの制限時間。初期値10秒。バースト発動で延長（最大+5秒） |
| **このは（Conoha）** | プレイアブルキャラクター1 |
| **あんず（Anzu）** | プレイアブルキャラクター2 |

### 開発者視点

| 用語 | 説明 |
|------|------|
| **GAME_TIME** | バトル制限時間の初期値（10秒）。`Constant.h` 行29 |
| **MAX_PLAYER_BP** | BPゲージの最大値（500）。`Constant.h` 行41 |
| **BP_INCREMENT** | タップ毎のBP増加基本量（10）。`Constant.h` 行42 |
| **BASE_DAMAGE_NORMAL** | 通常タップのダメージ値（10）。`Constant.h` 行33 |
| **BASE_DAMAGE_BURST** | バースト中タップのダメージ値（15）。`Constant.h` 行34 |
| **MAX_BURST_TIME** | バースト継続時間（2秒）。`Constant.h` 行43 |
| **BURST_GAME_TIME_INCREMENT** | バースト1回あたりのゲーム時間延長値（1秒）。`Constant.h` 行44 |
| **MAX_UP_GAME_TIME** | バーストによるゲーム時間延長の最大累積値（5秒）。`Constant.h` 行30 |

---

## 2. クラス定義

### 2.1 シーン（Classes/scene/）

| クラス名 | 責務 | 関連ファイル |
|---------|------|-------------|
| **LoadingScene** | アプリ起動時のデータダウンロード・キャッシュ管理 | `Classes/scene/LoadingScene.h/.cpp` |
| **TitleScene** | タイトル画面表示、START ボタン処理 | `Classes/scene/TitleScene.h/.cpp` |
| **SelectScene** | キャラクター選択、バトルモード選択、統計情報表示 | `Classes/scene/SelectScene.h/.cpp` |
| **BattleScene** | バトル本体。タップ入力処理、ダメージ計算、バースト制御、タイマー管理 | `Classes/scene/BattleScene.h/.cpp` |
| **ResultScene** | バトル結果表示、スコア計算、データ保存、ソーシャル共有 | `Classes/scene/ResultScene.h/.cpp` |
| **StoryScene** | ストーリー表示。キャラクター立ち絵と会話テキストを表示 | `Classes/scene/StoryScene.h/.cpp` |
| **SelectStoryScene** | ストーリー選択画面。スクロールメニューでエピソード一覧表示 | `Classes/scene/SelectStoryScene.h/.cpp` |
| **MenuScene** | メニュー画面。お知らせ、レビュー、クレジットへのナビゲーション | `Classes/scene/MenuScene.h/.cpp` |
| **\*SceneLoader** | 各シーンの CocosBuilder ローダー。`.ccbi` ファイルからUI構築 | 各シーンに対応する `*SceneLoader.h/.cpp` |

### 2.2 コア（Classes/core/）

| クラス名 | 責務 | パターン | 関連ファイル |
|---------|------|---------|-------------|
| **GameManager** | ゲーム全体の状態管理（画面モード、キャラ選択、バトルモード、バトル結果） | シングルトン | `Classes/core/GameManager.h/.cpp` |
| **Constant** | ゲーム定数、enum定義、アセットリスト、create_funcテンプレート | 静的クラス | `Classes/core/Constant.h` |
| **LabelAttributedBMFont** | 属性付きビットマップフォントラベル | - | `Classes/core/LabelAttributedBMFont.h/.cpp` |
| **ScrollMenuView** | スクロール可能なメニュービュー | - | `Classes/core/ScrollMenuView.h/.cpp` |
| **ScrollMenu** | スクロールメニューのデータ管理 | - | `Classes/core/ScrollMenu.h/.cpp` |
| **ScrollBarView** | スクロールバー付きビュー | - | `Classes/core/ScrollBarView.h/.cpp` |
| **ScrollViewWrapper** | Cocos2d-x ScrollView のラッパー | - | `Classes/core/ScrollViewWrapper.h/.cpp` |
| **Scale9SpriteWrapper** | 9スライス画像のラッパー | - | `Classes/core/Scale9SpriteWrapper.h/.cpp` |

### 2.3 アクター（Classes/actor/）

| クラス名 | 責務 | 継承関係 | 関連ファイル |
|---------|------|---------|-------------|
| **PlayerBattleInfo** | プレイヤーのバトル情報管理（ランク、BP、タップ数、バースト回数、画像） | Ref | `Classes/actor/PlayerBattleInfo.h/.cpp` |
| **EnemyCharacter** | 敵キャラクターの基底クラス（HP管理、画像生成） | Ref | `Classes/actor/EnemyCharacter.h/.cpp` |
| **EnemyNormalCharacter** | 通常敵キャラクター。ImageEnemy = EnemyNormal | EnemyCharacter | `Classes/actor/EnemyNormalCharacter.h/.cpp` |
| **EnemyBossCharacter** | ボス敵キャラクター。ImageEnemy = EnemyBoss | EnemyCharacter | `Classes/actor/EnemyBossCharacter.h/.cpp` |

### 2.4 ファクトリー（Classes/factory/）

| クラス名 | 責務 | 関連ファイル |
|---------|------|-------------|
| **CharacterCreator** | キャラクター Sprite の生成・変更。スケール制御（DOUBLE=150, NORMAL=100, HARF=60） | `Classes/factory/CharacterCreator.h/.cpp` |
| **TextCreator** | テキストラベル（BMFont）の生成。通常フォント・指定フォント対応 | `Classes/factory/TextCreator.h/.cpp` |
| **BattleActionCreator** | バトルアニメーション生成（敵出現、攻撃、バーストカットイン、ダメージ、撃破） | `Classes/factory/BattleActionCreator.h/.cpp` |

### 2.5 リソース管理（Classes/resources/）

| クラス名 | 責務 | パターン | 関連ファイル |
|---------|------|---------|-------------|
| **UserDataStore** | ゲームデータの永続保存。Cocos2d-x UserDefault を使用。バトル回数、ランク、スコア等を管理 | シングルトン | `Classes/resources/UserDataStore.h/.cpp` |
| **SoundManager** | BGM/SE/ボイスの再生管理。SimpleAudioEngine を使用 | シングルトン | `Classes/resources/SoundManager.h/.cpp` |
| **EffectManager** | 戦闘エフェクトのフレームアニメーション管理 | シングルトン | `Classes/resources/EffectManager.h/.cpp` |
| **JsonLoader** | HTTP GETによるJSONダウンロードとパース。picojsonライブラリ使用 | - | `Classes/resources/JsonLoader.h/.cpp` |
| **DownloadCacheManager** | ファイルキャッシュ管理。存在確認、読み書き、コールバック実行 | - | `Classes/resources/DownloadCacheManager.h/.cpp` |
| **AppsInformation** | 外部のアプリ情報・シナリオ情報の取得と管理 | - | `Classes/resources/AppsInformation.h/.cpp` |

### 2.6 プラットフォーム連携（Classes/tools/）

| クラス名 | 責務 | 関連ファイル |
|---------|------|-------------|
| **AppCCloudPlugin** | AppC Cloud SDK連携。広告表示、データストア、リーダーボード、課金、リワード機能 | `Classes/tools/AppCCloudPlugin.h/.cpp/.mm` |
| **GoogleAnalyticsTracker** | Google Analyticsでのスクリーンビュー送信 | `Classes/tools/GoogleAnalyticsTracker.h/.cpp/.mm`, `GoogleAnalyticsTracker_JNI.h/.cpp` |
| **NativeLauncher** | ネイティブ機能呼び出し（ツイート作成、URL表示、App Storeレビュー） | `Classes/tools/NativeLauncher.h/.cpp/.mm` |

---

## 3. 列挙型（Enum）定義

### 3.1 ゲーム状態

| Enum | 値 | 定義箇所 |
|------|-----|---------|
| **ScreenMode** | `ScreenModeSd` (SD), `ScreenModeHd` (HD) | `GameManager.h` |
| **BattleMode** | `BattleModeNormal` (通常), `BattleModeBoss` (ボス) | `GameManager.h` |
| **CharaSelect** | `Conoha` (0), `Anzu` (1), `VsBoss` (2) | `Constant.h` 行48-68 |

### 3.2 アセット識別

| Enum | 説明 | 定義箇所 |
|------|------|---------|
| **ImagePersona** | キャラクター立ち絵の種別（PersonaSelect, PersonaIcon, PersonaBattle1-3, PersonaStory） | `Constant.h` 行70-80 |
| **ImageEnemy** | 敵画像の種別（EnemyNormal: 19種, EnemyBoss: 1種） | `Constant.h` 行82-95 |
| **ImageEffect** | エフェクト画像の種別（ImageNormal: 3種, ImageBurst: 6種） | `Constant.h` 行130-140 |
| **SoundEffect** | 効果音の種別（SoundNormal: 2種, SoundBurst: 3種） | `Constant.h` 行145-155 |
| **Voice** | ボイスの種別（Select, Ready, NormalAttack, BurstAttack, BattleEnd, EnemyDefeat） | `Constant.h` 行160-170 |

### 3.3 ダウンロード状態

| Enum | 値 | 定義箇所 |
|------|-----|---------|
| **DownloadStatus** | `BeforeDownload`, `SendRequest`, `ResponseError`, `ResponseFailed`, `SaveResponseData`, `WritingCacheData`, `WritedCacheData` | `JsonLoader.h` 行18-27 |
| **LoadStatus** | `BeforeLoad`, `DataDownload`, `ReadError`, `ReadSuccess`, `LoadComplete` | `DownloadCacheManager.h` 行32-39 |
| **LoadingProgress** | `PreStart`, `AppsLoading`, `ScenarioLoading`, `Complete` | `LoadingScene.h` 行18-23 |
| **AppsInfoCacheStatus** | `ExistCache` (0), `NoCache` | `LoadingScene.h` |

---

## 4. データ構造

### 4.1 PlayerBattleInfo の属性

| 属性 | 型 | 説明 |
|------|-----|------|
| `rank` | int | プレイヤーランク |
| `bp` | int | バーストパワー（0〜500） |
| `tapCount` | int | バトル中のタップ数 |
| `burstCount` | int | バトル中のバースト実行回数 |
| `iconImage` | Sprite* | キャラクターアイコン |
| `cutInImage1` | Sprite* | カットイン画像1 |
| `cutInImage2` | Sprite* | カットイン画像2 |
| `cutInImage3` | Sprite* | カットイン画像3 |

関連コード: `Classes/actor/PlayerBattleInfo.h` (行1-31)

### 4.2 EnemyCharacter の属性

| 属性 | 型 | 説明 |
|------|-----|------|
| `imageEnemy` | Constant::ImageEnemy | 敵タイプ（readonly） |
| `hp` | int | 現在HP |
| `maxHp` | int | 最大HP |
| `image` | Sprite* | 敵の表示画像 |

関連コード: `Classes/actor/EnemyCharacter.h` (行1-25)

### 4.3 GameManager の属性

| 属性 | 型 | 説明 |
|------|-----|------|
| `screenMode` | ScreenMode | 画面解像度モード（SD/HD） |
| `charaSelect` | Constant::CharaSelect | 選択中のキャラクター |
| `battleMode` | BattleMode | バトルモード（通常/ボス） |
| `battleRank` | int | 現在のバトルランク |
| `battleDamagePoint` | int | バトル中のダメージポイント |
| `tapCount` | int | バトル中のタップ数 |
| `burstCount` | int | バトル中のバースト回数 |

関連コード: `Classes/core/GameManager.h` (行18-48)

### 4.4 UserDefault 保存キー

| キー定数 | 保存内容 | 型 |
|---------|---------|-----|
| `DATA_STORED` | データストア初期化フラグ | bool |
| `BATTLE_COUNT` | バトル実施回数 | int |
| `RANK` | 現在ランク | int |
| `TOTAL_RANK` | 累計ランク経験値 | int |
| `RANK_LIST` | キャラクター別ランク | JSON文字列 `{"conoha":"1","anzu":"1"}` |
| `TOTAL_SCORE` | 累計スコア | int |
| `TOTAL_TAP` | 累計タップ数 | int |
| `TOTAL_BURST` | 累計バースト回数 | int |

関連コード: `Classes/core/Constant.h` (行253-264)

---

## 5. 計算式

| 計算項目 | 公式 | 定義箇所 |
|---------|------|---------|
| 通常敵HP | `900 + random(0-9)×10 + floor(battleRank/10)×50` | `EnemyCharacter.cpp` 行26-29 |
| ボス敵HP | `10000 + floor(battleRank/10)×50` | `EnemyCharacter.cpp` 行33-34 |
| BP増加量 | `10 + floor(rank/5)` | `PlayerBattleInfo.cpp` 行86 |
| BP率 | `bp × 100 / 500` | `PlayerBattleInfo.cpp` 行79 |
| 敵HP率 | `hp × 100 / maxHp` | `EnemyCharacter.cpp` 行48-51 |
| スコア | `battleDamagePoint×10 + tapCount×10 + burstCount×1000` | `ResultScene.cpp` 行62-68 |

---

## 6. アセット命名規則

### キャラクター画像

| パターン | 例 | 用途 |
|---------|-----|------|
| キャラ略称 + 番号 | `conoha_select.png` | 選択画面用立ち絵 |
| 敵略称 | `anpo.png`, `bis.png`, `mino.png` | 通常敵画像（19種） |
| ボス名 | `Hecatoncheir_3L.png` | ボス敵画像 |

### エフェクト画像

| パターン | 例 | 用途 |
|---------|-----|------|
| `ef{番号}-{フレーム}.png` | `ef22-0.png`, `ef22-1.png` | フレームアニメーション用 |

### 音声ファイル

| パターン | 例 | 形式 |
|---------|-----|------|
| `bgm_{名前}.mp3` | `bgm_battle.mp3` | BGM |
| `se_{名前}.mp3` | `se_battle_blow.mp3` | 効果音 |
| `{キャラ略称}{番号}` | `i18.wav` (このは), `u16.wav` (あんず) | ボイス |

### CocosBuilder

| ファイル | 対応シーン |
|---------|----------|
| `BattleScene.ccbi` | BattleScene, LoadingScene, StoryScene |
| `SelectScene.ccbi` | SelectScene |
| `ResultScene.ccbi` | ResultScene |
| `TitleScene.ccbi` | TitleScene |
| `SelectStoryScene.ccbi` | SelectStoryScene |
| `SelectSubScene.ccbi` | MenuScene |

関連コード: `Classes/core/Constant.h` (行70-206), `Resources/` ディレクトリ
