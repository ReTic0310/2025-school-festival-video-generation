# 🚀 クイックスタートガイド

## 📍 動画ファイルの配置場所

動画は **`inputs/`** フォルダに入れてください！

```bash
# 例: 動画をinputsフォルダにコピー
cp ~/Videos/my_video.mp4 inputs/

# または複数の動画を一度に
cp ~/Videos/*.mp4 inputs/
```

### フォルダ構成

```
video_generation/
├── inputs/          ← ここに入力動画を配置！
│   ├── video1.mp4
│   ├── video2.mp4
│   └── ...
├── outputs/         ← 処理結果が自動生成される
│   ├── costume_change_traditional_upscaled.mp4
│   ├── character_replace_robot_upscaled.mp4
│   └── ...
└── prompts.json     ← 編集内容を定義
```

## 🔄 処理フロー

```
入力動画 (任意の解像度、例: 1080x1920)
  ↓ (元の解像度を自動検出して記憶)
Lucy Edit: テキストプロンプトで編集 (832x480)
  ↓
SeedVR2: 元の解像度にアップスケール (1080x1920)
  ↓
出力: 入力と同じ解像度・アスペクト比の学習データ
```

**✨ 自動解像度保持機能**: 入力動画の解像度とアスペクト比を自動検出し、必ず元の形式で出力されます！

## ⚡ おすすめの実行方法（VRAM フル活用！）

**パイプラインは GPU VRAM を最大限活用するように最適化されています:**

- Lucy Edit: モデルを完全に GPU に載せて最高速度で処理
- SeedVR2: VRAM に応じて最適な batch_size を自動設定

### ステップ 1: VRAM 容量を確認

```bash
uv run python check_vram.py
```

出力例：

```
GPU: NVIDIA GeForce RTX 4090
総VRAM: 24.0 GB

🚀 推奨設定（高速・高品質）:
  SeedVR2モデル: 3B FP8 または 7B FP16
  batch_size: 9-12
  num_frames: 81

実行例:
  uv run python main.py process inputs/video.mp4 prompts.json outputs/ --batch-size 9
```

### ステップ 2: 最適化モードで実行（一番簡単！）

```bash
# VRAMを自動で最大限活用して実行
uv run python run_optimal.py inputs/your_video.mp4
```

これだけで、あなたの GPU の VRAM を最大限に活用した最速の設定で処理されます！

## 🎯 VRAM 別の最適 batch_size

`run_optimal.py` が自動で設定しますが、参考までに：

| VRAM 容量 | 自動設定される batch_size | 処理速度   | 品質  |
| --------- | ------------------------- | ---------- | ----- |
| 48GB+     | 20                        | 超高速     | 最高  |
| 40GB      | 16                        | 高速       | 最高  |
| 32GB      | 12                        | 高速       | 高    |
| 24GB      | 9                         | 標準高速   | 高    |
| 20GB      | 7                         | 標準       | 標準  |
| 18GB      | 6                         | 標準       | 標準  |
| 12GB      | 3                         | 遅め       | 低め※ |
| <12GB     | 1                         | 非常に遅い | 低め※ |

※ batch_size < 5 では時間的整合性が無効化されます

## 📝 完全な実行手順

### 1. 環境構築（初回のみ）

#### ステップ 1: FFmpeg のインストール

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# または自動インストールスクリプト
./install_ffmpeg.sh

# 確認
ffmpeg -version
```

#### ステップ 2: Python 依存関係

```bash
uv run python main.py setup
```

### 2. 動画を配置

```bash
cp /path/to/your_video.mp4 inputs/
```

### 3. プロンプトを編集（オプション）

`prompts.json` を開いて、希望する編集内容をカスタマイズ。
デフォルトでは 6 パターンの編集が定義されています。

### 4. 実行！

```bash
# 最も簡単な方法（おすすめ）
uv run python run_optimal.py inputs/your_video.mp4

# または手動で設定
uv run python main.py process inputs/your_video.mp4 prompts.json outputs/ --batch-size 9
```

### 5. 結果を確認

```bash
# 生成された動画を確認
ls -lh outputs/

# 動画を再生
vlc outputs/costume_change_traditional_upscaled.mp4
```

## 💡 処理時間の目安

**3 秒（81 フレーム）の動画、6 パターン編集の場合：**

| GPU         | VRAM | batch_size | 合計処理時間 |
| ----------- | ---- | ---------- | ------------ |
| RTX 4090    | 24GB | 9          | 30-60 分     |
| RTX 3090    | 24GB | 9          | 40-80 分     |
| A100        | 40GB | 16         | 20-40 分     |
| H100        | 80GB | 20         | 15-30 分     |
| RTX 3080 Ti | 12GB | 3          | 60-120 分※   |

※ 時間的整合性なし

## 🔥 高速化のコツ

### 1. まず Lucy Edit のみで確認

```bash
# SeedVR2をスキップして高速にプロンプトをテスト
uv run python main.py process inputs/video.mp4 prompts.json outputs/ --skip-seedvr2

# 結果が良ければ完全版を実行
uv run python run_optimal.py inputs/video.mp4
```

### 2. プロンプトを絞る

最初は `prompts.json` の中から 1-2 個だけテストし、満足したら全パターン実行。

```json
{
  "edit_prompts": [
    {
      "id": "test_01",
      "prompt": "...",
      "negative_prompt": "..."
    }
    // 他のプロンプトは一時的にコメントアウトまたは削除
  ]
}
```

### 3. VRAM を最大限活用

他の GPU 使用アプリケーションを閉じて、VRAM を空ける：

```bash
# GPU使用状況を確認
nvidia-smi

# 必要に応じて他のプロセスを停止
```

## 📦 クラス別の複数動画を一括処理

機械学習のデータ拡張に最適！

### フォルダ構造

```
inputs/
  hold/
    hold_0000.mp4
    hold_0001.mp4
  wave/
    wave_0000.mp4
  clap/
    clap_0000.mp4
```

### 実行方法

```bash
# 1. 動画を配置
mkdir -p inputs/hold inputs/wave inputs/clap
cp ~/Videos/hold/*.mp4 inputs/hold/
cp ~/Videos/wave/*.mp4 inputs/wave/

# 2. 一括処理実行（VRAMフル活用）
uv run python run_batch.py

# 最大生成数を制限（例: 100個まで）
uv run python run_batch.py --max-videos 100
```

### 出力結果

各クラスごとに、各動画 × 各プロンプトの組み合わせが生成されます：

```
outputs/
  hold/
    hold_0000_costume_change_traditional_upscaled.mp4
    hold_0000_character_replace_robot_upscaled.mp4
    hold_0001_costume_change_traditional_upscaled.mp4
    ...
  wave/
    wave_0000_costume_change_traditional_upscaled.mp4
    ...
```

**詳細**: [BATCH_PROCESSING_JP.md](BATCH_PROCESSING_JP.md)

## ❓ よくある質問

### Q: 動画はどこに入れればいい？

**A:**

- 単一動画: `inputs/` フォルダに直接配置
- 複数動画（クラス別）: `inputs/クラス名/` に配置

### Q: 出力はどこに保存される？

**A:** `outputs/` フォルダに自動生成されます。

### Q: 一番速い実行方法は？

**A:** `uv run python run_optimal.py inputs/video.mp4` を使ってください。VRAM を自動で最大限活用します。

### Q: VRAM が足りないと出た場合は？

**A:** 以下を試してください：

1. フレーム数を減らす: `--num-frames 49` または `33`
2. batch_size を手動で下げる: `--batch-size 3`
3. まず Lucy Edit のみ: `--skip-seedvr2`

### Q: FFmpeg が見つからないエラーが出る

**A:** FFmpeg をインストールしてください：

```bash
sudo apt-get install -y ffmpeg
# または
./install_ffmpeg.sh
```

その後、不足パッケージを再インストール：

```bash
# 全依存関係を同期
uv sync

# または個別にインストール
uv add imageio imageio-ffmpeg ftfy
```

### Q: プロンプトはどう書けばいい？

**A:** `prompts.json` にサンプルが 6 個入っています。それを参考に、20-30 語で詳細に記述してください。

### Q: 複数の動画を一度に処理できる？

**A:** はい！クラス別のバッチ処理を使ってください：

```bash
# クラスごとに動画を配置
mkdir -p inputs/class1 inputs/class2
cp ~/Videos/class1/*.mp4 inputs/class1/
cp ~/Videos/class2/*.mp4 inputs/class2/

# 一括処理
uv run python run_batch.py
```

または、bash ループで順次処理：

```bash
for video in inputs/*.mp4; do
  uv run python run_optimal.py "$video"
done
```

## 🎉 完成！

これで準備完了です！
動画を `inputs/` に入れて、`run_optimal.py` を実行するだけで、
VRAM をフル活用した最速の動画編集が始まります！

質問があれば README.md を参照してください。
