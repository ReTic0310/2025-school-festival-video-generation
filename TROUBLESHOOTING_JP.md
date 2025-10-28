# 🔧 トラブルシューティングガイド

よくあるエラーと解決方法をまとめました。

## 📋 目次

1. [モデルが見つからない](#モデルが見つからない)
2. [パッケージが不足](#パッケージが不足)
3. [VRAM 不足](#vram不足)
4. [動画処理エラー](#動画処理エラー)
5. [クイックフィックス](#クイックフィックス)

---

## モデルが見つからない

### エラー: `Repository Not Found` または `LucyEditPipeline が見つからない`

**原因**: diffusers が古いバージョンまたは git 版でない

**解決方法**:

```bash
# diffusers の git 版を強制再インストール
uv add --force "diffusers @ git+https://github.com/huggingface/diffusers"

# 確認
uv run python -c "from diffusers import LucyEditPipeline, AutoencoderKLWan; print('✓ OK')"
```

---

## パッケージが不足

### エラー: `name 'ftfy' is not defined`

**原因**: `ftfy` パッケージが不足

**解決方法**:

```bash
uv add ftfy
# または
uv sync
```

### エラー: `load_video requires the imageio library and ffmpeg`

**原因**: imageio または FFmpeg が不足

**解決方法**:

```bash
# FFmpeg をインストール
sudo apt-get update && sudo apt-get install -y ffmpeg
# または
./install_ffmpeg.sh

# imageio をインストール
uv add imageio imageio-ffmpeg
# または
uv sync
```

### エラー: `enable_vae_slicing が見つからない`

**原因**: Lucy EditPipeline に存在しないメソッド（修正済み）

**解決方法**:

```bash
# 最新のコードを取得
git pull
```

---

## VRAM 不足

### エラー: `torch.cuda.OutOfMemoryError`

**原因**: GPU の VRAM が不足

**解決方法 1**: batch_size を減らす

```bash
uv run python run_batch.py --max-videos 50 --batch-size 3
```

**解決方法 2**: num_frames を減らす

```bash
uv run python main.py batch-process inputs/ prompts.json outputs/ --num-frames 49
```

**解決方法 3**: まず Lucy Edit のみ実行

```bash
uv run python main.py batch-process inputs/ prompts.json outputs/ --skip-seedvr2
```

---

## 動画処理エラー

### エラー: 動画が読み込めない

**原因**: 動画ファイルが破損または非対応形式

**解決方法**:

```bash
# ffmpeg で再エンコード
ffmpeg -i input.mp4 -c:v libx264 -c:a aac -strict experimental output.mp4
```

### エラー: 出力動画が生成されない

**確認項目**:

```bash
# 1. 入力動画が存在するか
ls -lh inputs/*/

# 2. プロンプトファイルが正しいか
cat prompts.json

# 3. 出力ディレクトリに書き込み権限があるか
ls -ld outputs/

# 4. ディスク容量が十分か
df -h
```

---

## クイックフィックス

### 全ての依存関係を一度に修正

```bash
# クイックフィックススクリプトを実行
./quick_fix.sh
```

または手動で：

```bash
# 1. FFmpeg をインストール
sudo apt-get update && sudo apt-get install -y ffmpeg

# 2. Python 依存関係を同期
uv sync

# 3. 環境確認
uv run python main.py setup

# 4. テスト実行
uv run python test_lucy_edit.py
```

---

## エラー別クイックリファレンス

| エラーメッセージ              | 解決コマンド                                          |
| ----------------------------- | ----------------------------------------------------- |
| `Repository Not Found`        | `uv add --force "diffusers @ git+..."`                |
| `name 'ftfy' is not defined`  | `uv add ftfy`                                         |
| `load_video requires imageio` | `uv add imageio imageio-ffmpeg` + FFmpeg インストール |
| `OutOfMemoryError`            | `--batch-size 3` または `--num-frames 49`             |
| `enable_vae_slicing`          | コードを最新版に更新                                  |

---

## それでも解決しない場合

### ステップ 1: 環境をリセット

```bash
# 仮想環境を削除
rm -rf .venv

# 依存関係を再インストール
uv sync

# 環境確認
uv run python main.py setup
```

### ステップ 2: システム情報を確認

```bash
# Python バージョン
python --version

# CUDA バージョン
nvidia-smi

# ディスク容量
df -h

# メモリ使用量
free -h
```

### ステップ 3: ログを確認

```bash
# 詳細なエラーログを取得
uv run python run_batch.py --max-videos 1 2>&1 | tee error_log.txt

# ログを確認
cat error_log.txt
```

---

## よくある質問

### Q: 初回実行が非常に遅い

**A**: モデルのダウンロードに時間がかかります（Lucy Edit: 約 20GB）。初回のみです。

### Q: 処理が途中で止まる

**A**: VRAM 不足の可能性があります。`--batch-size` を小さくしてください。

### Q: 動画の品質が悪い

**A**: 以下を試してください：

- プロンプトをより詳細に（20-30 語）
- `num_frames` を増やす（49 → 81）
- `batch_size` を 5 以上に設定（時間的整合性）

### Q: 全ての動画が失敗する

**A**: 環境構築をやり直してください：

```bash
./quick_fix.sh
uv run python main.py setup
uv run python test_lucy_edit.py
```

---

## サポート情報

- **GitHub Issues**: 問題を報告
- **README.md**: 基本的な使用方法
- **QUICKSTART_JP.md**: クイックスタート
- **BATCH_PROCESSING_JP.md**: バッチ処理の詳細

---

**最終更新**: 2025 年 10 月 22 日
