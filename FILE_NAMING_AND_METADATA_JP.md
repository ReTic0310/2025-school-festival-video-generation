# ファイル命名ルールとメタデータ構造

## 📝 ファイル命名ルール

### 基本的な命名規則

```
{元の動画名}_{プロンプトID}_{処理段階}.mp4
```

### 命名の構成要素

1. **元の動画名**: 拡張子を除いたファイル名（stem）
2. **プロンプト ID**: `prompts.json` で定義された `id` フィールド
3. **処理段階**: `edited`（Lucy Edit 後）または `upscaled`（SeedVR2 後）

## 🎬 具体例

### 単一動画の処理

**入力動画**:

```
dance_video.mp4
```

**Lucy Edit 実行後** (`lucy_outputs/`):

```
dance_video_costume_change_to_labcoat_edited.mp4
dance_video_costume_change_to_labcoat_metadata.json
dance_video_background_change_to_office_edited.mp4
dance_video_background_change_to_office_metadata.json
dance_video_gender_presentation_to_feminine_edited.mp4
dance_video_gender_presentation_to_feminine_metadata.json
```

**SeedVR2 実行後** (`outputs/`):

```
dance_video_costume_change_to_labcoat_upscaled.mp4
dance_video_background_change_to_office_upscaled.mp4
dance_video_gender_presentation_to_feminine_upscaled.mp4
```

### バッチ処理（クラス別）

**入力構造**:

```
inputs/
  hold/
    hold_0000.mp4
    hold_0001.mp4
  wave/
    wave_0000.mp4
```

**Lucy Edit 実行後** (`lucy_outputs/`):

```
lucy_outputs/
  hold/
    hold_0000_costume_change_to_labcoat_edited.mp4
    hold_0000_costume_change_to_labcoat_metadata.json
    hold_0000_background_change_to_office_edited.mp4
    hold_0000_background_change_to_office_metadata.json
    hold_0001_costume_change_to_labcoat_edited.mp4
    hold_0001_costume_change_to_labcoat_metadata.json
  wave/
    wave_0000_costume_change_to_labcoat_edited.mp4
    wave_0000_costume_change_to_labcoat_metadata.json
```

**SeedVR2 実行後** (`outputs/`):

```
outputs/
  hold/
    hold_0000_costume_change_to_labcoat_upscaled.mp4
    hold_0000_background_change_to_office_upscaled.mp4
    hold_0001_costume_change_to_labcoat_upscaled.mp4
  wave/
    wave_0000_costume_change_to_labcoat_upscaled.mp4
```

## 📋 命名ルールの詳細

### Lucy Edit 実行後のファイル

```python
# コードでの生成方法
video_name = Path(input_video).stem  # 拡張子なしのファイル名
output_filename = f"{video_name}_{prompt_id}_edited.mp4"

# 例
# input_video = "hold_0000.mp4"
# prompt_id = "costume_change_to_labcoat"
# → "hold_0000_costume_change_to_labcoat_edited.mp4"
```

**ファイルセット**:

- 動画ファイル: `{video_name}_{prompt_id}_edited.mp4`
- メタデータ: `{video_name}_{prompt_id}_metadata.json`

### SeedVR2 実行後のファイル

```python
# "_edited" を削除してベース名を取得
if video_name.endswith("_edited"):
    base_name = video_name[:-7]  # "_edited" を削除
else:
    base_name = video_name

output_filename = f"{base_name}_upscaled.mp4"

# 例
# video_name = "hold_0000_costume_change_to_labcoat_edited"
# → base_name = "hold_0000_costume_change_to_labcoat"
# → "hold_0000_costume_change_to_labcoat_upscaled.mp4"
```

**ファイル**:

- 動画ファイルのみ: `{base_name}_upscaled.mp4`

## 📊 メタデータ構造

### 基本構造

メタデータは JSON 形式で保存され、編集済み動画と同じ場所に配置されます。

### メタデータファイルの内容

**基本フィールド**（必須）:

```json
{
  "original_width": 1080,
  "original_height": 1920,
  "edited_width": 832,
  "edited_height": 480,
  "source_video": "inputs/hold/hold_0000.mp4",
  "prompt_id": "costume_change_to_labcoat",
  "edited_video": "lucy_outputs/hold/hold_0000_costume_change_to_labcoat_edited.mp4",
  "timestamp": "2025-10-23T15:30:45.123456"
}
```

**追加フィールド**（オプション）:

```json
{
  // ... 基本フィールド ...

  "class_name": "hold",
  "prompt": "Change ONLY the clothing to a clean white lab coat...",
  "negative_prompt": "no pose change, no motion change...",
  "num_frames": 100
}
```

### フィールド説明

| フィールド名      | 型     | 説明                     | 用途                         |
| ----------------- | ------ | ------------------------ | ---------------------------- |
| `original_width`  | int    | 元動画の幅（ピクセル）   | アップスケール時の目標解像度 |
| `original_height` | int    | 元動画の高さ（ピクセル） | アップスケール時の目標解像度 |
| `edited_width`    | int    | 編集後の幅（通常 832）   | 情報記録                     |
| `edited_height`   | int    | 編集後の高さ（通常 480） | 情報記録                     |
| `source_video`    | string | 元動画のパス             | トレーサビリティ             |
| `prompt_id`       | string | プロンプト ID            | 識別用                       |
| `edited_video`    | string | 編集済み動画のパス       | 参照用                       |
| `timestamp`       | string | 生成日時（ISO 8601）     | 記録用                       |
| `class_name`      | string | クラス名（バッチ処理時） | 分類用                       |
| `prompt`          | string | 実際のプロンプトテキスト | 記録用                       |
| `negative_prompt` | string | ネガティブプロンプト     | 記録用                       |
| `num_frames`      | int    | 使用したフレーム数       | 記録用                       |

### メタデータの実例

#### 例 1: 単一動画処理

**ファイル名**: `dance_video_costume_change_to_labcoat_metadata.json`

```json
{
  "original_width": 1080,
  "original_height": 1920,
  "edited_width": 832,
  "edited_height": 480,
  "source_video": "inputs/dance_video.mp4",
  "prompt_id": "costume_change_to_labcoat",
  "edited_video": "lucy_outputs/dance_video_costume_change_to_labcoat_edited.mp4",
  "timestamp": "2025-10-23T15:30:45.123456",
  "prompt": "Change ONLY the clothing to a clean white lab coat worn over the existing outfit.",
  "negative_prompt": "no pose change, no motion change, no background change",
  "num_frames": 100
}
```

#### 例 2: バッチ処理（クラス別）

**ファイル名**: `hold_0000_background_change_to_office_metadata.json`

```json
{
  "original_width": 1920,
  "original_height": 1080,
  "edited_width": 832,
  "edited_height": 480,
  "source_video": "inputs/hold/hold_0000.mp4",
  "prompt_id": "background_change_to_office",
  "edited_video": "lucy_outputs/hold/hold_0000_background_change_to_office_edited.mp4",
  "timestamp": "2025-10-23T16:45:30.987654",
  "class_name": "hold",
  "prompt": "Change ONLY the background to a modern office environment.",
  "negative_prompt": "no pose change, no clothing change, no lighting mismatch",
  "num_frames": 120
}
```

## 🔍 メタデータの用途

### 1. アップスケール時の解像度復元

SeedVR2 が元の解像度に正確に戻すために使用:

```python
metadata = load_metadata("hold_0000_costume_change_to_labcoat_edited.mp4")
original_width = metadata["original_width"]   # 1080
original_height = metadata["original_height"] # 1920

# この解像度でアップスケール
seedvr2.upscale_video(
    input_video_path=edited_video,
    target_width=original_width,
    target_height=original_height,
)
```

### 2. トレーサビリティ

どの元動画から、どのプロンプトで、どのように生成されたかを追跡:

```python
metadata = load_metadata("hold_0000_costume_change_to_labcoat_edited.mp4")

print(f"元動画: {metadata['source_video']}")
print(f"プロンプト: {metadata['prompt']}")
print(f"生成日時: {metadata['timestamp']}")
```

### 3. バッチ処理の管理

クラス別に処理結果を管理:

```python
metadata = load_metadata("hold_0000_costume_change_to_labcoat_edited.mp4")

print(f"クラス: {metadata['class_name']}")
print(f"フレーム数: {metadata['num_frames']}")
```

## 📂 ディレクトリ構造の全体像

### 完全な処理フロー

```
プロジェクトルート/
│
├─ inputs/                          # 元動画
│   ├─ hold/
│   │   ├─ hold_0000.mp4           (1080x1920, 100フレーム)
│   │   └─ hold_0001.mp4           (1080x1920, 120フレーム)
│   └─ wave/
│       └─ wave_0000.mp4           (1920x1080, 80フレーム)
│
├─ lucy_outputs/                    # Lucy Edit処理後
│   ├─ hold/
│   │   ├─ hold_0000_costume_change_to_labcoat_edited.mp4      (832x480)
│   │   ├─ hold_0000_costume_change_to_labcoat_metadata.json
│   │   ├─ hold_0000_background_change_to_office_edited.mp4    (832x480)
│   │   ├─ hold_0000_background_change_to_office_metadata.json
│   │   ├─ hold_0001_costume_change_to_labcoat_edited.mp4      (832x480)
│   │   └─ hold_0001_costume_change_to_labcoat_metadata.json
│   └─ wave/
│       ├─ wave_0000_costume_change_to_labcoat_edited.mp4      (832x480)
│       └─ wave_0000_costume_change_to_labcoat_metadata.json
│
└─ outputs/                         # SeedVR2処理後（最終出力）
    ├─ hold/
    │   ├─ hold_0000_costume_change_to_labcoat_upscaled.mp4    (1080x1920)
    │   ├─ hold_0000_background_change_to_office_upscaled.mp4  (1080x1920)
    │   └─ hold_0001_costume_change_to_labcoat_upscaled.mp4    (1080x1920)
    └─ wave/
        └─ wave_0000_costume_change_to_labcoat_upscaled.mp4    (1920x1080)
```

## 🎯 命名規則のメリット

### 1. 一貫性

全ての生成動画が同じルールで命名されるため、管理が容易。

### 2. 識別性

ファイル名だけで以下が分かる:

- 元動画: `hold_0000`
- 適用したプロンプト: `costume_change_to_labcoat`
- 処理段階: `edited` or `upscaled`

### 3. 自動処理

```bash
# 編集済み動画だけを検索
find lucy_outputs/ -name "*_edited.mp4"

# 特定のプロンプトの動画を検索
find lucy_outputs/ -name "*costume_change_to_labcoat*.mp4"

# 特定のクラスの動画を検索
find lucy_outputs/hold/ -name "*.mp4"
```

### 4. ソート可能

ファイル名でソートすると自然な順序になる:

```
hold_0000_background_change_to_office_edited.mp4
hold_0000_costume_change_to_labcoat_edited.mp4
hold_0001_background_change_to_office_edited.mp4
hold_0001_costume_change_to_labcoat_edited.mp4
```

## 💡 使用例

### 例 1: メタデータから情報取得

```python
from video_pipeline.metadata import load_metadata

# メタデータ読み込み
metadata = load_metadata("lucy_outputs/hold/hold_0000_costume_change_to_labcoat_edited.mp4")

# 情報表示
print(f"元動画: {metadata['source_video']}")
print(f"元の解像度: {metadata['original_width']}x{metadata['original_height']}")
print(f"編集後の解像度: {metadata['edited_width']}x{metadata['edited_height']}")
print(f"プロンプト: {metadata['prompt']}")
print(f"フレーム数: {metadata['num_frames']}")
print(f"生成日時: {metadata['timestamp']}")
```

### 例 2: 編集済み動画の検索

```python
from video_pipeline.metadata import find_edited_videos

# 特定ディレクトリから編集済み動画を検索
edited_videos = find_edited_videos("lucy_outputs/hold/")

for video in edited_videos:
    print(f"編集済み動画: {video}")
    # lucy_outputs/hold/hold_0000_costume_change_to_labcoat_edited.mp4
    # lucy_outputs/hold/hold_0000_background_change_to_office_edited.mp4
    # ...
```

### 例 3: クラス別の編集済み動画検索

```python
from video_pipeline.metadata import find_edited_videos_recursive

# ルートディレクトリからクラスごとに検索
class_videos = find_edited_videos_recursive("lucy_outputs/")

for class_name, videos in class_videos.items():
    print(f"クラス: {class_name}")
    for video in videos:
        print(f"  - {video}")
```

## 📚 まとめ

### 命名ルール

- **Lucy Edit 後**: `{元の動画名}_{プロンプトID}_edited.mp4`
- **メタデータ**: `{元の動画名}_{プロンプトID}_metadata.json`
- **SeedVR2 後**: `{元の動画名}_{プロンプトID}_upscaled.mp4`

### メタデータの役割

1. **解像度情報保持**: 元の解像度に正確にアップスケール
2. **トレーサビリティ**: 生成履歴の追跡
3. **プロンプト記録**: 使用したプロンプトの保存
4. **フレーム数記録**: 処理時の設定保存

### ファイル管理のベストプラクティス

1. メタデータファイルは削除しない（アップスケール時に必要）
2. クラス別にディレクトリを分けて整理
3. ファイル名から処理段階を判断
4. 定期的にバックアップ

---

**作成日**: 2025 年 10 月 23 日  
**バージョン**: 1.0.0
