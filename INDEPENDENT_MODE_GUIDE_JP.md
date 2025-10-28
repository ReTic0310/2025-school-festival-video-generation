# Lucy Edit と SeedVR2 の独立実行モード

このガイドでは、Lucy Edit と SeedVR2 を独立して実行する新しいワークフローについて説明します。

## 🎯 概要

従来の一連処理（Lucy Edit → SeedVR2）に加えて、2 段階に分けて処理できるようになりました：

1. **ステップ 1**: Lucy Edit で編集済み動画を生成（832x480）
2. **ステップ 2**: 後から SeedVR2 でアップスケール（元の解像度に戻す）

## ✨ メリット

- **段階的処理**: Lucy Edit の結果を確認してからアップスケール可能
- **柔軟性**: 編集済み動画を別の環境でアップスケール可能
- **リソース管理**: GPU/VRAM の使用を時間的に分散
- **デバッグ**: 各段階で問題を切り分けやすい
- **再利用性**: 同じ編集済み動画を異なる設定でアップスケール可能

## 📦 新しいコマンド

### 1. `generate-edits` - Lucy Edit のみ実行（単一動画）

```bash
uv run python main.py generate-edits <入力動画> <プロンプトJSON> <出力ディレクトリ>
```

**例**:

```bash
uv run python main.py generate-edits inputs/hold/hold_0000.mp4 prompts.json lucy_outputs/
```

### 2. `batch-generate-edits` - Lucy Edit バッチ処理（クラス別）

```bash
uv run python main.py batch-generate-edits <入力ディレクトリ> <プロンプトJSON> <出力ディレクトリ>
```

**例**:

```bash
uv run python main.py batch-generate-edits inputs/ prompts.json lucy_outputs/
```

**オプション**:

- `--num-frames N`: フレーム数（デフォルト: 81）
- `--max-videos N`: 最大生成動画数
- `--random-seed N`: ランダムサンプリングのシード値

### 3. `upscale` - SeedVR2 のみ実行（単一ディレクトリ）

```bash
uv run python main.py upscale <入力ディレクトリ> <出力ディレクトリ>
```

**例**:

```bash
uv run python main.py upscale lucy_outputs/ outputs/
```

### 4. `batch-upscale` - SeedVR2 バッチ処理（クラス別）

```bash
uv run python main.py batch-upscale <入力ディレクトリ> <出力ディレクトリ>
```

**例**:

```bash
uv run python main.py batch-upscale lucy_outputs/ outputs/
```

**オプション**:

- `--batch-size N`: SeedVR2 のバッチサイズ（デフォルト: 自動設定）

## 🚀 便利スクリプト

### `run_generate_edits.py` - Lucy Edit 一括実行

VRAM 設定を気にせず、簡単に Lucy Edit バッチ処理を実行：

```bash
uv run python run_generate_edits.py
```

**オプション**:

```bash
uv run python run_generate_edits.py --max-videos 100 --num-frames 81
```

### `run_upscale.py` - SeedVR2 一括実行

VRAM 最適化設定で、編集済み動画を一括アップスケール：

```bash
uv run python run_upscale.py
```

**オプション**:

```bash
uv run python run_upscale.py --input-dir lucy_outputs --output-dir outputs
```

## 📁 ファイル構造

### 入力（元動画）

```
inputs/
  hold/
    hold_0000.mp4
    hold_0001.mp4
  advance/
    advance_0000.mp4
```

### ステップ 1: Lucy Edit で編集（832x480）

```bash
uv run python run_generate_edits.py
```

**出力**:

```
lucy_outputs/
  hold/
    hold_0000_costume_change_to_labcoat_edited.mp4       # 832x480の編集済み動画
    hold_0000_costume_change_to_labcoat_metadata.json    # 元の解像度情報
    hold_0000_background_change_to_office_edited.mp4
    hold_0000_background_change_to_office_metadata.json
    hold_0001_costume_change_to_labcoat_edited.mp4
    hold_0001_costume_change_to_labcoat_metadata.json
  advance/
    advance_0000_costume_change_to_labcoat_edited.mp4
    advance_0000_costume_change_to_labcoat_metadata.json
```

### ステップ 2: SeedVR2 でアップスケール（元の解像度に戻す）

```bash
uv run python run_upscale.py
```

**出力**:

```
outputs/
  hold/
    hold_0000_costume_change_to_labcoat_upscaled.mp4     # 元の解像度に戻った動画
    hold_0000_background_change_to_office_upscaled.mp4
    hold_0001_costume_change_to_labcoat_upscaled.mp4
  advance/
    advance_0000_costume_change_to_labcoat_upscaled.mp4
```

## 📝 メタデータファイル

各編集済み動画には、対応するメタデータファイルが生成されます：

**例**: `hold_0000_costume_change_to_labcoat_metadata.json`

```json
{
  "original_width": 1080,
  "original_height": 1920,
  "edited_width": 832,
  "edited_height": 480,
  "source_video": "inputs/hold/hold_0000.mp4",
  "prompt_id": "costume_change_to_labcoat",
  "edited_video": "lucy_outputs/hold/hold_0000_costume_change_to_labcoat_edited.mp4",
  "timestamp": "2025-10-23T10:30:00",
  "class_name": "hold",
  "prompt": "Change ONLY the clothing to a clean white lab coat...",
  "negative_prompt": "no pose change, no motion change...",
  "num_frames": 81
}
```

このメタデータは、SeedVR2 が元の解像度に正確にアップスケールするために使用されます。

## 💡 使用例

### 例 1: 完全な 2 段階ワークフロー

```bash
# ステップ1: Lucy Editで編集動画を生成
uv run python run_generate_edits.py

# 結果を確認（832x480の編集済み動画）
ls lucy_outputs/hold/

# ステップ2: 満足したらアップスケール実行
uv run python run_upscale.py

# 最終結果を確認
ls outputs/hold/
```

### 例 2: 一部だけアップスケール

```bash
# まず全ての編集済み動画を生成
uv run python run_generate_edits.py

# 特定のクラスだけアップスケール
uv run python main.py upscale lucy_outputs/hold/ outputs/hold/ --batch-size 9
```

### 例 3: 異なる環境でアップスケール

```bash
# GPU1（編集用）でLucy Editを実行
uv run python run_generate_edits.py

# 編集済み動画をGPU2（アップスケール用）にコピー
scp -r lucy_outputs/ gpu2:/path/to/project/

# GPU2でアップスケール実行
ssh gpu2
cd /path/to/project/
uv run python run_upscale.py
```

### 例 4: 最大生成数を制限

```bash
# 100個だけ編集動画を生成
uv run python run_generate_edits.py --max-videos 100

# 全てアップスケール
uv run python run_upscale.py
```

## ⚙️ 処理時間の目安

### Lucy Edit のみ（GPU 使用）

- 1 動画 ×1 プロンプト: 約 3 分
- 10 動画 ×5 プロンプト: 約 150 分（2.5 時間）

### SeedVR2 のみ（GPU 使用）

- 24GB VRAM, batch_size=9: 1 動画約 5 分
- 18GB VRAM, batch_size=6: 1 動画約 7 分

## 🔄 従来の一連処理との比較

### 従来の方法（一連処理）

```bash
# 一度に全て処理（Lucy Edit → SeedVR2）
uv run python run_batch.py
```

**メリット**:

- 1 コマンドで完了
- 中間ファイルが不要

**デメリット**:

- Lucy Edit の結果を確認できない
- 長時間 GPU を占有
- エラー時に最初からやり直し

### 新しい方法（独立実行）

```bash
# ステップ1: Lucy Edit
uv run python run_generate_edits.py

# ステップ2: SeedVR2
uv run python run_upscale.py
```

**メリット**:

- 各段階で結果を確認可能
- GPU 使用を時間的に分散
- エラー時に該当ステップのみやり直し
- 別環境でアップスケール可能

**デメリット**:

- 2 コマンド必要
- 中間ファイル（編集済み動画）が必要

## 🎓 ベストプラクティス

1. **最初は少数でテスト**

   ```bash
   uv run python run_generate_edits.py --max-videos 10
   uv run python run_upscale.py
   ```

2. **Lucy Edit の結果を確認**

   - `lucy_outputs/`の動画を確認
   - プロンプトを調整
   - 満足したら本番実行

3. **ディスク容量に注意**

   - 編集済み動画（832x480）: 約 5-10MB/本
   - アップスケール後（1080x1920）: 約 20-40MB/本
   - 不要になった編集済み動画は削除可能

4. **メタデータファイルは保持**
   - `*_metadata.json`は小さいので残しておく
   - 後から再アップスケールする場合に必要

## 🔧 トラブルシューティング

### メタデータファイルが見つからない

**エラー**: `FileNotFoundError: メタデータファイルが見つかりません`

**原因**: 編集済み動画に対応する`*_metadata.json`がない

**対処法**:

```bash
# Lucy Editから再実行
uv run python run_generate_edits.py
```

### 編集済み動画が見つからない

**エラー**: `編集済み動画（*_edited.mp4）が見つかりません`

**原因**: `lucy_outputs/`が空、または間違ったディレクトリを指定

**対処法**:

```bash
# Lucy Editを先に実行
uv run python run_generate_edits.py

# またはディレクトリを確認
ls lucy_outputs/
```

### アップスケールで OOM エラー

**エラー**: `torch.cuda.OutOfMemoryError`

**対処法**:

```bash
# batch_sizeを手動で下げる
uv run python main.py batch-upscale lucy_outputs/ outputs/ --batch-size 3
```

## 📚 関連ドキュメント

- [README.md](README.md) - プロジェクト全体の概要
- [BATCH_PROCESSING_JP.md](BATCH_PROCESSING_JP.md) - バッチ処理の詳細
- [TROUBLESHOOTING_JP.md](TROUBLESHOOTING_JP.md) - トラブルシューティング

---

**作成日**: 2025 年 10 月 23 日  
**バージョン**: 1.0.0
