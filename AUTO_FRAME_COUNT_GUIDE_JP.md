# 入力動画と同じフレーム数で処理する機能

## 🎯 概要

以前は Lucy Edit のフレーム数が **81 固定** でしたが、**入力動画と同じフレーム数で処理できる**ように改修しました！

## ✨ 新機能

### 自動フレーム数取得

- **デフォルト動作**: `--num-frames` を指定しない場合、入力動画のフレーム数を自動取得
- **FPS も自動取得**: 入力動画の FPS も自動的に使用
- **手動指定も可能**: 従来通り `--num-frames` で明示的に指定も可能

## 🚀 使用方法

### 方法 1: 自動フレーム数（推奨！）

```bash
# オプションなしで実行 → 入力動画と同じフレーム数を自動使用
uv run python run_generate_edits.py
```

**動作**:

- 各入力動画のフレーム数を自動取得
- FPS も自動取得
- 出力動画は入力動画と同じフレーム数・FPS になる

### 方法 2: 手動でフレーム数指定

```bash
# 従来通り、明示的にフレーム数を指定
uv run python run_generate_edits.py --num-frames 81

# 短い動画にする
uv run python run_generate_edits.py --num-frames 49

# 長い動画にする
uv run python run_generate_edits.py --num-frames 121
```

## 📊 動作例

### 例 1: 異なるフレーム数の動画を一括処理

```
inputs/
  backward/
    backward_0000.mp4  (100フレーム, 30fps)
    backward_0001.mp4  (150フレーム, 24fps)
  forward/
    forward_0000.mp4   (80フレーム, 25fps)
    forward_0001.mp4   (120フレーム, 30fps)

実行:
uv run python run_generate_edits.py

結果:
lucy_outputs/
  backward/
    backward_0000_prompt1_edited.mp4  (100フレーム, 30fps) ← 元と同じ
    backward_0001_prompt1_edited.mp4  (150フレーム, 24fps) ← 元と同じ
  forward/
    forward_0000_prompt1_edited.mp4   (80フレーム, 25fps)  ← 元と同じ
    forward_0001_prompt1_edited.mp4   (120フレーム, 30fps) ← 元と同じ
```

### 例 2: 統一したフレーム数で処理

```bash
# 全ての動画を81フレームで統一
uv run python run_generate_edits.py --num-frames 81

# 結果: 全ての出力動画が81フレームになる
```

## 💡 メリット

### 1. 元の動画の尺を保持

```
入力動画が5秒   → 出力動画も5秒
入力動画が10秒  → 出力動画も10秒
```

以前は全て約 3.4 秒（81 フレーム ÷ 24fps）に固定されていました。

### 2. 異なる長さの動画を柔軟に処理

クラスごとに動画の長さが異なっていても問題なし！

### 3. FPS も保持

```
入力動画が30fps  → 出力動画も30fps
入力動画が24fps  → 出力動画も24fps
入力動画が60fps  → 出力動画も60fps
```

## ⚙️ 技術的な詳細

### 自動取得の仕組み

```python
# Lucy Editプロセッサが自動で以下を実行:

import cv2

cap = cv2.VideoCapture(input_video_path)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)
cap.release()

# これらの値を使って処理
```

### デフォルト値の変更

**以前**:

```python
num_frames: int = 81  # 固定
fps: int = 24         # 固定
```

**現在**:

```python
num_frames: int = None  # None = 自動取得
fps: int = None         # None = 自動取得
```

## 📋 コマンドオプション

### generate-edits コマンド

```bash
uv run python main.py generate-edits <入力動画> <プロンプト> <出力ディレクトリ> [オプション]

オプション:
  --num-frames N    フレーム数（デフォルト: 入力動画と同じ）
```

### batch-generate-edits コマンド

```bash
uv run python main.py batch-generate-edits <入力ディレクトリ> <プロンプト> <出力ディレクトリ> [オプション]

オプション:
  --num-frames N    フレーム数（デフォルト: 各入力動画と同じ）
  --max-videos N    最大生成動画数
```

### 便利スクリプト

```bash
# 自動フレーム数（推奨）
uv run python run_generate_edits.py

# 手動指定
uv run python run_generate_edits.py --num-frames 81
```

## 🎓 使用例

### ケース 1: 短い動画（1-2 秒）を処理

```bash
# 入力動画: 30-50フレーム程度

# 自動で処理（推奨）
uv run python run_generate_edits.py

# 結果: 各動画の元の長さを保持
```

### ケース 2: 長い動画（5-10 秒）を処理

```bash
# 入力動画: 120-300フレーム程度

# 自動で処理
uv run python run_generate_edits.py

# 結果: 各動画の元の長さを保持
```

**注意**: フレーム数が多いほど処理時間と VRAM 使用量が増加します。

### ケース 3: 長い動画を短くして処理（VRAM 節約）

```bash
# 入力動画: 300フレーム（10秒）

# 短くして処理（VRAMが少ない場合）
uv run python run_generate_edits.py --num-frames 81

# 結果: 全て約3.4秒の動画になる
```

## ⚠️ 注意事項

### VRAM との関係

フレーム数が多いほど VRAM を多く消費します：

| フレーム数 | 概算 VRAM | GPU 推奨 |
| ---------- | --------- | -------- |
| 49         | 約 16GB   | 18GB+    |
| 81         | 約 20GB   | 24GB+    |
| 121        | 約 28GB   | 32GB+    |
| 161        | 約 36GB   | 40GB+    |

**VRAM が不足する場合**:

```bash
# フレーム数を手動で減らす
uv run python run_generate_edits.py --num-frames 49
```

### 処理時間

フレーム数が多いほど処理時間も増加：

| フレーム数 | 処理時間（概算） |
| ---------- | ---------------- |
| 49         | 約 2 分/本       |
| 81         | 約 3 分/本       |
| 121        | 約 4.5 分/本     |
| 161        | 約 6 分/本       |

## 🔄 既存コマンドとの互換性

### process コマンド（一連処理）

```bash
# 従来通り動作
uv run python main.py process inputs/video.mp4 prompts.json outputs/

# --num-framesも従来通り使用可能
uv run python main.py process inputs/video.mp4 prompts.json outputs/ --num-frames 81
```

### batch-process コマンド（一連処理）

```bash
# 従来通り動作
uv run python run_batch.py

# 自動フレーム数にも対応
# （内部的にprocess処理で各動画の設定を使用）
```

## 📚 まとめ

### 推奨される使い方

```bash
# 基本: 何も指定しない（自動フレーム数）
uv run python run_generate_edits.py

理由:
✅ 元の動画の尺を保持
✅ 各動画に最適なフレーム数
✅ FPSも保持
✅ 手間なし
```

### 手動指定が必要な場合

```bash
# VRAM不足の場合
uv run python run_generate_edits.py --num-frames 49

# 動画の長さを統一したい場合
uv run python run_generate_edits.py --num-frames 81
```

---

**作成日**: 2025 年 10 月 23 日  
**バージョン**: 1.0.0
