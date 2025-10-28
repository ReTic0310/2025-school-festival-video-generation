# Git バックアップセットアップガイド

このガイドでは、プロジェクトを Git にバックアップする方法を説明します。

## 📋 概要

このプロジェクトは、**ロジック部分のみ**をバージョン管理し、重いファイル（動画、モデル）は除外する設定になっています。

## ✅ バージョン管理に含まれるもの

### コードとロジック

- ✅ Python ソースコード（`*.py`）
- ✅ コマンド実装（`commands/`）
- ✅ パイプライン実装（`video_pipeline/`）

### 設定ファイル

- ✅ `pyproject.toml` - プロジェクト設定
- ✅ `uv.lock` - 依存関係ロックファイル（再現性のため）
- ✅ `prompts.json` - プロンプト定義
- ✅ `sample_metadata.json` - メタデータサンプル

### ドキュメント

- ✅ `README.md` - プロジェクト概要
- ✅ `*.md` - すべてのマークダウンドキュメント

### スクリプト

- ✅ `*.sh` - シェルスクリプト
- ✅ `run_*.py` - 実行スクリプト

### フォルダ構造

- ✅ `inputs/` - 空フォルダとして保持（`.gitkeep`で維持）
- ✅ `outputs/` - 空フォルダとして保持
- ✅ `lucy_outputs/` - 空フォルダとして保持
- ✅ サブディレクトリ（8 クラス分）も保持

## ❌ バージョン管理から除外されるもの

### 重いファイル

- ❌ 動画ファイル（`*.mp4`, `*.avi`, `*.mov`など）
- ❌ 画像ファイル（`*.jpg`, `*.png`など）
- ❌ メタデータファイル（`*_metadata.json`）

### モデルとキャッシュ

- ❌ `ComfyUI-SeedVR2_VideoUpscaler/` - SeedVR2 リポジトリ（setup 時に自動クローン）
- ❌ Hugging Face キャッシュ（`.cache/`, `huggingface/`）
- ❌ モデルファイル（`*.safetensors`, `*.bin`, `*.pth`など）

### 開発環境

- ❌ 仮想環境（`.venv/`, `venv/`）
- ❌ Python キャッシュ（`__pycache__/`, `*.pyc`）
- ❌ IDE ファイル（`.vscode/`, `.idea/`）

### ログと一時ファイル

- ❌ ログファイル（`*.log`, `batch_log.txt`）
- ❌ 一時ファイル（`*.tmp`, `/tmp/`）

## 🚀 初回セットアップ

### 1. Git リポジトリの初期化

```bash
cd /home/ifl-admin/Desktop/repository/video_generation

# Gitリポジトリを初期化
git init

# ユーザー情報を設定（初回のみ）
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 2. ファイルをステージング

```bash
# すべてのファイルを追加（.gitignoreが自動的にフィルタリング）
git add .

# 追加されたファイルを確認
git status
```

### 3. 初回コミット

```bash
# 初回コミット
git commit -m "Initial commit: Lucy Edit + SeedVR2 video processing pipeline"
```

## 📤 リモートリポジトリへのプッシュ

### GitHub/GitLab にプッシュする場合

```bash
# リモートリポジトリを追加
git remote add origin https://github.com/yourusername/video_generation.git

# または SSH
git remote add origin git@github.com:yourusername/video_generation.git

# プッシュ
git branch -M main
git push -u origin main
```

## 🔍 確認コマンド

### バージョン管理されるファイルを確認

```bash
# 追加されるファイルを確認
git status

# 追加される予定のファイル一覧
git ls-files
```

### 除外されるファイルを確認

```bash
# 除外されたファイルを確認
git status --ignored

# 特定のファイルが除外されるか確認
git check-ignore inputs/down/*.mp4
```

### .gitkeep ファイルの確認

```bash
# すべての.gitkeepファイルを表示
find inputs outputs lucy_outputs -name ".gitkeep"
```

## 📊 ファイルサイズの目安

### バージョン管理対象（軽量）

- Python コード: 約 50-100KB
- ドキュメント: 約 100-200KB
- 設定ファイル: 約 10-50KB
- `.gitkeep`ファイル: 各 100B 程度

**合計**: 約 1-2MB（非常に軽量）

### 除外される重いファイル（参考）

- 動画ファイル: 1 本あたり 5-40MB
- モデルキャッシュ: 数 GB ～数十 GB
- ComfyUI リポジトリ: 数百 MB

## 🔄 日常的な使い方

### 変更をコミット

```bash
# 変更を確認
git status

# 変更をステージング
git add .

# コミット
git commit -m "Add: 新機能の追加"

# プッシュ
git push
```

### 変更を取得

```bash
# リモートから最新を取得
git pull
```

## 🎯 ベストプラクティス

### 1. コミットメッセージの書き方

```bash
# 機能追加
git commit -m "Add: 新しいバッチ処理コマンドを追加"

# バグ修正
git commit -m "Fix: Lucy Edit の解像度検出バグを修正"

# ドキュメント更新
git commit -m "Docs: READMEにVRAM推奨設定を追加"

# リファクタリング
git commit -m "Refactor: コマンド実装をモジュール化"
```

### 2. ブランチを活用

```bash
# 新機能開発用のブランチを作成
git checkout -b feature/new-upscaler

# 作業後、mainにマージ
git checkout main
git merge feature/new-upscaler
```

### 3. 定期的なバックアップ

```bash
# 1日の終わりにコミット＆プッシュ
git add .
git commit -m "Update: 今日の作業内容"
git push
```

## 🆘 トラブルシューティング

### 動画ファイルが追加されてしまう

```bash
# すでにステージングされた動画を削除
git rm --cached inputs/down/*.mp4

# .gitignoreを再確認
cat .gitignore | grep mp4
```

### フォルダが空で追加されない

`.gitkeep`ファイルが存在するか確認：

```bash
ls -la inputs/
ls -la inputs/down/
```

なければ作成：

```bash
touch inputs/down/.gitkeep
git add inputs/down/.gitkeep
```

### ComfyUI リポジトリが追加されてしまう

```bash
# キャッシュから削除
git rm -r --cached ComfyUI-SeedVR2_VideoUpscaler/

# .gitignoreを確認
grep ComfyUI .gitignore
```

## 📚 関連ドキュメント

- [README.md](README.md) - プロジェクト全体の概要
- [QUICKSTART_JP.md](QUICKSTART_JP.md) - クイックスタートガイド
- [.gitignore](.gitignore) - 除外ルールの定義

## ✨ まとめ

この設定により：

1. ✅ **軽量**: リポジトリサイズは数 MB 程度
2. ✅ **完全**: すべてのロジックとドキュメントを保持
3. ✅ **再現可能**: `uv.lock`で依存関係を固定
4. ✅ **構造保持**: フォルダ構造は`.gitkeep`で維持

プロジェクトのロジック部分のみを効率的にバックアップできます！

---

**作成日**: 2025 年 10 月 28 日  
**バージョン**: 1.0.0
