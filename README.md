# Lucy Edit + SeedVR2 動画処理パイプライン

1080x1920 の動画に対して、テキストプロンプトで様々な編集を加え、AI の学習用データを拡張するパイプラインです。

## 🎯 目的

テキストプロンプトを使って動画を自動編集し、高品質な学習データを大量生成する。

## 🔄 処理フロー

```
入力: 任意の解像度の動画（例: 1080x1920）
  ↓ (元の解像度を記憶)
  ↓ (自動リサイズ)
Lucy Edit: テキストプロンプトで編集 (832x480)
  ↓
SeedVR2: 元の解像度にアップスケール (1080x1920)
  ↓
出力: 入力と同じ解像度・アスペクト比の拡張データ
```

**重要**: 入力動画の解像度とアスペクト比を自動検出し、出力動画は必ず元の形式で生成されます。

## 📦 使用モデル

### Lucy Edit Dev (5B)

- **モデル ID**: `decart-ai/Lucy-Edit-Dev`
- **提供元**: DecartAI ([Hugging Face](https://huggingface.co/decart-ai/Lucy-Edit-Dev))
- **役割**: テキストプロンプトによる動画編集
- **得意な編集**: 衣装変更、キャラクター置換、シーン変換
- **処理解像度**: 832x480（固定）
- **VRAM 最適化**: モデルを完全に GPU に載せて最大速度で処理
- **重要**: 入力動画は任意解像度で OK。自動で 832x480 にリサイズされ、元の解像度情報を保持

### SeedVR2 (3B or 7B)

- **役割**: 編集済み動画を元の解像度にアップスケール
- **特徴**: 時間的整合性を保ちながら高解像度化
- **推奨**: 3B FP8 版（VRAM 効率重視）
- **制約**: batch_size 5 以上で時間的整合性が有効

## 🚀 クイックスタート

### 1. 環境構築

#### ステップ 1: FFmpeg のインストール

動画処理に必要な FFmpeg をインストールします：

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# または自動インストールスクリプトを使用
./install_ffmpeg.sh

# インストール確認
ffmpeg -version
```

#### ステップ 2: Python 依存関係のインストール

```bash
# 環境セットアップ（依存関係インストール + SeedVR2リポジトリクローン）
uv run python main.py setup
```

### 2. 動画ファイルの配置

動画ファイルを `inputs/` フォルダに配置します：

```bash
# inputsフォルダに動画をコピー
cp /path/to/your_video.mp4 inputs/

# または直接プロジェクト直下に配置してもOK
cp /path/to/your_video.mp4 ./
```

### 3. プロンプトファイルの編集

`prompts.json`を編集して、希望する編集内容を定義：

```json
{
  "edit_prompts": [
    {
      "id": "costume_change_traditional",
      "prompt": "Change the person's outfit to a beautiful traditional Japanese kimono...",
      "negative_prompt": "blurry, low quality, distorted..."
    }
  ]
}
```

### 4. 動画処理の実行

#### 🎯 単一動画の処理

##### 方法 A: VRAM フル活用モード（おすすめ！）

GPU の VRAM を最大限活用して最速で処理します：

```bash
# VRAM容量を確認
uv run python check_vram.py

# 最適設定で自動実行
uv run python run_optimal.py inputs/your_video.mp4
```

##### 方法 B: 手動で設定を指定

```bash
# 基本的な使用方法
uv run python main.py process inputs/your_video.mp4 prompts.json outputs/

# batch_sizeを指定（VRAMフル活用）
uv run python main.py process inputs/your_video.mp4 prompts.json outputs/ --batch-size 9

# フレーム数を変更
uv run python main.py process inputs/your_video.mp4 prompts.json outputs/ --num-frames 49
```

#### 📦 クラス別の複数動画を一括処理

機械学習のデータ拡張に最適！クラスごとに分類された複数動画を一括処理します。

```bash
# フォルダ構造を作成
mkdir -p inputs/hold inputs/wave inputs/clap

# 各クラスに動画を配置
cp ~/Videos/hold/*.mp4 inputs/hold/
cp ~/Videos/wave/*.mp4 inputs/wave/
cp ~/Videos/clap/*.mp4 inputs/clap/

# 一括処理を実行（VRAMフル活用）
uv run python run_batch.py

# 最大生成数を制限（例: 100個まで）
uv run python run_batch.py --max-videos 100
```

**入力例**:

```
inputs/
  hold/
    hold_0000.mp4
    hold_0001.mp4
  wave/
    wave_0000.mp4
```

**出力例** (6 プロンプトの場合):

```
outputs/
  hold/
    hold_0000_costume_change_traditional_upscaled.mp4
    hold_0000_character_replace_robot_upscaled.mp4
    hold_0000_scene_transform_cyberpunk_upscaled.mp4
    hold_0000_costume_change_superhero_upscaled.mp4
    hold_0000_scene_transform_fantasy_forest_upscaled.mp4
    hold_0000_character_replace_anime_style_upscaled.mp4
    hold_0001_costume_change_traditional_upscaled.mp4
    ...
  wave/
    wave_0000_costume_change_traditional_upscaled.mp4
    ...
```

詳細は **[BATCH_PROCESSING_JP.md](BATCH_PROCESSING_JP.md)** を参照してください。

## 🔀 独立実行モード（NEW!）

Lucy Edit と SeedVR2 を**別々に実行**できるようになりました！

### メリット

- **段階的処理**: Lucy Edit の結果を確認してからアップスケール可能
- **柔軟性**: 編集済み動画を別の環境でアップスケール可能
- **リソース管理**: GPU/VRAM の使用を時間的に分散

### 使い方

```bash
# ステップ1: Lucy Editで編集動画を生成（832x480）
uv run python run_generate_edits.py

# 結果確認（lucy_outputs/フォルダ）
ls lucy_outputs/hold/
# → hold_0000_costume_change_to_labcoat_edited.mp4
# → hold_0000_costume_change_to_labcoat_metadata.json

# ステップ2: 後からアップスケール実行（元の解像度に戻す）
uv run python run_upscale.py

# 最終結果（outputs/フォルダ）
ls outputs/hold/
# → hold_0000_costume_change_to_labcoat_upscaled.mp4
```

**詳細は [INDEPENDENT_MODE_GUIDE_JP.md](INDEPENDENT_MODE_GUIDE_JP.md) を参照してください。**

## 🎬 フレーム数の自動取得（NEW!）

入力動画と同じフレーム数・FPS で出力できるようになりました！

```bash
# デフォルト: 入力動画と同じフレーム数を自動使用
uv run python run_generate_edits.py

# 手動指定も可能
uv run python run_generate_edits.py --num-frames 81
```

**メリット**:

- ✅ 元の動画の尺を保持
- ✅ 各動画に最適なフレーム数
- ✅ FPS も自動取得

**詳細は [AUTO_FRAME_COUNT_GUIDE_JP.md](AUTO_FRAME_COUNT_GUIDE_JP.md) を参照してください。**

## 💾 VRAM 別推奨設定

| VRAM  | SeedVR2 モデル | batch_size | 処理時間/動画 | 品質 |
| ----- | -------------- | ---------- | ------------- | ---- |
| 18GB  | 3B FP8         | 5          | 7-15 分       | 標準 |
| 24GB  | 3B FP8         | 9          | 5-10 分       | 高   |
| 24GB  | 7B FP16        | 5          | 8-12 分       | 最高 |
| 48GB+ | 7B FP16        | 20         | 3-7 分        | 最高 |

**重要**: batch_size 5 未満では時間的整合性が無効化されます。

## ⚙️ 処理パラメータ

### Lucy Edit

- `num_frames`: 81（約 3.4 秒 @ 24fps）推奨
- `fps`: 24（標準値）
- `guidance_scale`: 5.0（推奨値）
- `解像度`: 832x480（固定、変更不可）

### SeedVR2

- `target_resolution`: 1920（1080x1920 に戻す）
- `batch_size`: VRAM 容量に応じて設定
- `preserve_vram`: 有効化推奨（メモリ効率化）

## 📝 プロンプトの書き方

### 衣装変更

```
Change the [部位] to [詳細な説明] with [質感、色、スタイル]
```

例:

```
Change the person's outfit to a beautiful traditional Japanese kimono with intricate floral patterns in vibrant red and gold colors, maintaining the original pose and background lighting.
```

### キャラクター置換

```
Replace the person with [詳細な説明] featuring [特徴、外見、スタイル]
```

例:

```
Replace the person with a futuristic humanoid robot with sleek metallic silver body panels, glowing blue LED lights, and smooth reflective surface.
```

### シーン変換

```
Transform the scene into [詳細な説明] with [環境、照明、雰囲気]
```

例:

```
Transform the entire scene into a vibrant cyberpunk cityscape at night with neon lights in pink, blue, and purple reflecting off wet streets.
```

### コツ

- **詳細さが重要**: 20-30 語で詳細に記述
- **照明**: 照明の詳細を含める
- **質感**: 素材や質感を明示
- **構図**: 元の構図との関係を指定

## 🔧 トラブルシューティング

### OOM（メモリ不足）エラー

**症状**: `torch.cuda.OutOfMemoryError`

**対処法**:

1. batch_size を下げる

   ```bash
   uv run python main.py process ... --batch-size 3
   ```

2. num_frames を減らす

   ```bash
   uv run python main.py process ... --num-frames 49
   ```

3. SeedVR2 をスキップして編集のみ実行
   ```bash
   uv run python main.py process ... --skip-seedvr2
   ```

### Lucy Edit が見つからない

**症状**: `ImportError: LucyEditPipeline`

**原因**: diffusers が git 版でない

**対処法**:

```bash
# diffusersのgit版を強制再インストール
uv add --force "diffusers @ git+https://github.com/huggingface/diffusers"

# 確認
uv run python -c "from diffusers import LucyEditPipeline; print('OK')"
```

### FFmpeg が見つからない

**症状**: `load_video requires the imageio library and ffmpeg`

**原因**: FFmpeg がシステムにインストールされていない

**対処法**:

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# または自動インストールスクリプト
./install_ffmpeg.sh

# 確認
ffmpeg -version
```

その後、不足パッケージを再インストール：

```bash
# 全依存関係を同期
uv sync

# または個別にインストール
uv add imageio imageio-ffmpeg ftfy
```

### SeedVR2 が動かない

**症状**: モデルのロードエラー

**対処法**:

1. リポジトリの確認

   ```bash
   ls -la ComfyUI-SeedVR2_VideoUpscaler/
   ```

2. 再クローン

   ```bash
   rm -rf ComfyUI-SeedVR2_VideoUpscaler
   git clone https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler.git
   ```

3. フォールバック実装を使用（基本的なリサイズのみ）
   - エラーが出ても処理は継続されます

### 動画が生成されない

**確認項目**:

- [ ] 入力動画のパスが正しいか
- [ ] プロンプト JSON の形式が正しいか
- [ ] 出力ディレクトリに書き込み権限があるか
- [ ] VRAM が十分にあるか

## 📁 プロジェクト構成

```
video_generation/
├── main.py                            # CLIエントリーポイント
├── setup_environment.py               # 環境構築スクリプト
├── run_optimal.py                     # VRAM最適化実行スクリプト（一連処理）
├── run_batch.py                       # バッチ処理スクリプト（一連処理）
├── run_generate_edits.py              # Lucy Edit一括実行スクリプト（NEW!）
├── run_upscale.py                     # SeedVR2一括実行スクリプト（NEW!）
├── check_vram.py                      # VRAM確認スクリプト
├── pyproject.toml                     # uv依存関係定義
├── prompts.json                       # プロンプト定義
├── README.md                          # このファイル
├── INDEPENDENT_MODE_GUIDE_JP.md       # 独立実行モードガイド（NEW!）
├── BATCH_PROCESSING_JP.md             # バッチ処理ガイド
├── .gitignore                         # Git除外設定
├── inputs/                            # 入力動画を配置
├── outputs/                           # 出力動画が生成される
├── lucy_outputs/                      # 編集済み動画（独立モード用）
├── commands/                          # コマンド実装
│   ├── __init__.py
│   ├── setup.py                       # setupコマンド
│   ├── process.py                     # processコマンド（一連処理）
│   ├── batch_process.py               # batch-processコマンド（一連処理）
│   ├── generate_edits.py              # generate-editsコマンド（NEW!）
│   ├── batch_generate_edits.py        # batch-generate-editsコマンド（NEW!）
│   ├── upscale.py                     # upscaleコマンド（NEW!）
│   └── batch_upscale.py               # batch-upscaleコマンド（NEW!）
├── video_pipeline/                    # パイプライン実装
│   ├── __init__.py
│   ├── lucy_edit.py                   # Lucy Edit処理
│   ├── seedvr2.py                     # SeedVR2処理
│   ├── metadata.py                    # メタデータ管理（NEW!）
│   └── utils.py                       # ユーティリティ
└── ComfyUI-SeedVR2_VideoUpscaler/    # SeedVR2リポジトリ（setup時に自動クローン）
```

## 🎓 使用例

### 例 1: 単一動画を複数パターンで編集（VRAM 最適化）

```bash
# 動画をinputsフォルダに配置
cp /path/to/dance.mp4 inputs/

# VRAMフル活用で自動実行
uv run python run_optimal.py inputs/dance.mp4

# 結果: outputs/に6つの編集済み動画が生成される
# - costume_change_traditional_upscaled.mp4
# - character_replace_robot_upscaled.mp4
# - scene_transform_cyberpunk_upscaled.mp4
# - etc.
```

### 例 2: Lucy Edit のみ実行（低解像度で確認）

```bash
# SeedVR2をスキップして高速にテスト
uv run python main.py process inputs/dance.mp4 prompts.json outputs/ --skip-seedvr2

# 結果: 832x480の編集済み動画が生成される（アップスケールなし）
```

### 例 3: VRAM が少ない環境での実行

```bash
# 18GB VRAMの場合
uv run python main.py process inputs/dance.mp4 prompts.json outputs/ \
  --batch-size 5 \
  --num-frames 49

# 12GB VRAMの場合
uv run python main.py process inputs/dance.mp4 prompts.json outputs/ \
  --batch-size 1 \
  --num-frames 33
```

## 💡 ベストプラクティス

1. **段階的なテスト**

   - まず`--skip-seedvr2`で編集結果を確認
   - 問題なければ完全なパイプラインを実行

2. **プロンプトの反復改善**

   - 最初は 1-2 個のプロンプトでテスト
   - 結果を見て詳細度を調整
   - 満足したら本番バッチ処理

3. **VRAM 管理**

   - 処理前に GPU メモリをクリア
   - batch_size は余裕を持って設定
   - OOM が出たら段階的に削減

4. **一時ファイル**
   - 自動的に削除されるが、失敗時は手動確認
   - `/tmp/lucy_edit_*` を定期的にクリーンアップ

## 🔗 関連リンク

- [Lucy Edit Dev (Hugging Face)](https://huggingface.co/decart-ai/Lucy-Edit-Dev) - DecartAI 提供の動画編集モデル
- [Lucy Edit GitHub](https://github.com/DecartAI/lucy-edit) - 公式リポジトリ
- [SeedVR2 (ComfyUI)](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) - 動画アップスケーラー
- [diffusers](https://github.com/huggingface/diffusers) - Hugging Face の diffusion ライブラリ
- [uv](https://docs.astral.sh/uv/) - 高速 Python パッケージマネージャー

## 📚 プロジェクトドキュメント

- [README.md](README.md) - プロジェクト概要（このファイル）
- [INDEPENDENT_MODE_GUIDE_JP.md](INDEPENDENT_MODE_GUIDE_JP.md) - 独立実行モード完全ガイド
- [AUTO_FRAME_COUNT_GUIDE_JP.md](AUTO_FRAME_COUNT_GUIDE_JP.md) - フレーム数自動取得ガイド
- [FILE_NAMING_AND_METADATA_JP.md](FILE_NAMING_AND_METADATA_JP.md) - ファイル命名規則とメタデータ構造
- [VIDEO_GENERATION_LOGIC_JP.md](VIDEO_GENERATION_LOGIC_JP.md) - 動画生成の組み合わせロジック
- [OPTIMAL_6000_VIDEOS_JP.md](OPTIMAL_6000_VIDEOS_JP.md) - 6,000 本生成の最適な組み合わせ
- [BATCH_PROCESSING_JP.md](BATCH_PROCESSING_JP.md) - バッチ処理の詳細
- [TROUBLESHOOTING_JP.md](TROUBLESHOOTING_JP.md) - トラブルシューティング

## 📄 ライセンス

各コンポーネントのライセンスに従います：

- **Lucy Edit Dev**: LUCY EDIT DEV MODEL Non-Commercial License v1.0（非商用ライセンス）
  - 詳細: https://huggingface.co/decart-ai/Lucy-Edit-Dev
  - 商用利用には別途ライセンスが必要
- **SeedVR2**: リポジトリのライセンスを確認
- **このパイプライン**: 各モデルのライセンスに従う

## 🤝 貢献

バグ報告や機能提案は Issue でお願いします。

---

**作成日**: 2025 年 10 月 22 日  
**バージョン**: 0.1.0
