# ブラウザプレビューで縦横比を維持する（ResolutionPolicy.SHOW_ALL）

## 背景

- `project.json` で fitWidth: true / fitHeight: true に設定済みだが、ブラウザプレビューでウィンドウリサイズ時に縦横比が維持されない
- エディタの設定だけでは反映されないため、スクリプトから明示的に設定する案

## 案: view.setDesignResolutionSize を使用

`ResolutionPolicy.SHOW_ALL` = デザイン解像度の縦横比を維持し、画面に収まるようにスケーリング。余白は黒帯（レターボックス）。

### 修正対象

`game/assets/scripts/scene/TitleSceneController.ts`（起動シーン）

### 修正内容

import に `view` と `ResolutionPolicy` を追加し、`start()` の先頭で呼び出す:

```typescript
import { _decorator, Component, view, ResolutionPolicy } from 'cc';

// ...

start(): void {
    // 縦横比を維持（SHOW_ALL: 黒帯ありで全コンテンツ表示）
    view.setDesignResolutionSize(640, 1240, ResolutionPolicy.SHOW_ALL);

    // Play title BGM
    SoundManager.getInstance().playBGM('bgm_title');
    // ...
}
```

### ResolutionPolicy の選択肢

| ポリシー | 挙動 |
|---------|------|
| `SHOW_ALL` | 縦横比維持、黒帯あり、全コンテンツ表示 |
| `NO_BORDER` | 縦横比維持、黒帯なし、一部がクロップされる |
| `EXACT_FIT` | 画面全体に引き伸ばし（縦横比が崩れる） |
| `FIXED_HEIGHT` | 高さ固定、幅が変動 |
| `FIXED_WIDTH` | 幅固定、高さが変動 |

### 影響範囲

- スクリプトへの影響は TitleSceneController のみ（起動時に1回設定すれば全シーンに適用）
- ゲームロジックへの影響なし
- `view.getVisibleSize()` を使った相対座標計算は引き続き正常に動作

### 検証手順

1. TitleSceneController を修正
2. エディタでブラウザプレビュー実行
3. ブラウザウィンドウをリサイズして 640:1240 の縦横比が維持されることを確認

### 参考

- [Cocos Creator 3.8 Multi-Resolution Adaption](https://docs.cocos.com/creator/3.8/manual/en/ui-system/components/engine/multi-resolution.html)
- [ResolutionPolicy API](https://docs.cocos.com/creator/3.8/api/en/class/ResolutionPolicy)
