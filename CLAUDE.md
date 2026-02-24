# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Mikumo Burst Remake — a C++ 2D action/battle game built on **Cocos2d-x v3.8**. Multi-platform: iOS, Android, macOS, Windows, Linux. The game features characters Conoha and Anzu in tap-based battle gameplay with a burst mechanic.

The primary language is C++ (C++11). Comments and UI strings are in Japanese.

## Build Commands

**iOS/macOS (primary):** Open `proj.ios_mac/mikumo-burst.xcodeproj` in Xcode and build.

**Android:**
```bash
python proj.android/build_native.py  # requires NDK_ROOT env var
```

**Linux/CMake:**
```bash
cmake . -DUSE_CHIPMUNK=ON -DDEBUG_MODE=ON
make MyGame
```

**Windows:** Open `proj.win32/mikumo-burst.sln` in Visual Studio.

**Doxygen docs:** `doxygen docs/doxygen.config`

## Architecture

### Layer Structure

- **`Classes/scene/`** — Game scenes (BattleScene, ResultScene, SelectScene, TitleScene, etc.). Each scene has a companion `*SceneLoader` class for CocosBuilder integration.
- **`Classes/core/`** — Core game logic. `GameManager` (singleton) holds global game state (screen mode, character selection, battle mode). `Constant.h` defines all game parameters, enums, and asset lists.
- **`Classes/factory/`** — Factory classes: `CharacterCreator`, `TextCreator`, `BattleActionCreator`.
- **`Classes/resources/`** — Data/resource management: `UserDataStore` (persistent save data via UserDefault), `SoundManager`, `EffectManager`, `JsonLoader`, `DownloadCacheManager`.
- **`Classes/actor/`** — Game entities: `PlayerBattleInfo`, `EnemyCharacter`, `EnemyNormalCharacter`, `EnemyBossCharacter`.
- **`Classes/tools/`** — Platform integrations: AppC Cloud plugin, Google Analytics, native launchers. Uses `.mm` (Obj-C++) for iOS and JNI for Android.

### Key Patterns

- **Singletons**: `GameManager`, `SoundManager`, `EffectManager`, `UserDataStore` — all accessed via `::getInstance()`.
- **Scene/Loader pattern**: Scenes are loaded through CocosBuilder (`.ccbi` files in `Resources/`). Each scene class pairs with a `*SceneLoader` that calls `createScene()`.
- **Factory pattern**: Object creation is centralized in `Classes/factory/`.
- **`create_func` template** (in `Constant.h`): Variadic template for Cocos2d-x `create()` + `init()` + `autorelease()` boilerplate.

### Resolution Handling

Design base size is 320x480 (portrait). Two asset sets: `resources-iphone/` (SD) and `resources-iphonehd/` (HD 640x960). `AppDelegate.cpp` selects assets and sets `GameManager::screenMode` based on device screen size.

### Generated/Secret Files (gitignored)

- `Classes/core/DefineParameters.h` — Contains API keys (`__APPC_MEDIA_KEY`) and leaderboard IDs. Must be created locally; without it, `Constant.h` falls back to dummy values.
- `proj.android/res/values/defineParameters.xml` — Android equivalent.
- `proj.android/ant.properties` — Android signing config.

### Entry Point

`AppDelegate::applicationDidFinishLaunching()` → loads `LoadingScene` via CocosBuilder. Audio engine initialized at 60 FPS, effects volume 1.0, BGM volume 0.3.

## Claude Working Rules

### Decision Logging

重要な設計判断・方針決定が発生した場合は、
`ai/docs/logs/decision-log.md` に追記すること。

フォーマットは、
`ai/docs/templates/decision-log-entry.md` に従うこと。

軽微な修正は記録不要。

### Implementation Rules

- 実装前に影響範囲を特定する
- 破壊的変更は事前に明示する
- 推測で仕様を補完しない
