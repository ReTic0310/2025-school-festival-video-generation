# 動画生成の組み合わせロジック

## 📐 基本的な計算式

```
生成される動画総数 = Σ(各クラスの動画数) × プロンプト数
```

## 🔢 現在のプロジェクトの例

### 現在の状況（2025 年 10 月 23 日時点）

**入力動画**:

- クラス数: 8 個（backward, down, forward, grab, left, release, right, up）
- 各クラスの動画数: 1 本ずつ
- 動画総数: 8 本

**プロンプト**:

1. costume_change_to_labcoat（白衣に衣装変更）
2. background_change_to_office（背景をオフィスに）
3. gender_presentation_to_feminine（女性的な表現に）
4. add_background_snow（背景に雪を追加）
5. lighting_change_to_evening（夕方の照明に）

プロンプト数: 5 個

### 生成される動画数

```
8本（入力動画） × 5個（プロンプト） = 40本（生成動画）
```

## 📁 生成される動画の構造

### Lucy Edit 実行後（lucy_outputs/）

```
lucy_outputs/
  backward/
    backward_0000_costume_change_to_labcoat_edited.mp4
    backward_0000_costume_change_to_labcoat_metadata.json
    backward_0000_background_change_to_office_edited.mp4
    backward_0000_background_change_to_office_metadata.json
    backward_0000_gender_presentation_to_feminine_edited.mp4
    backward_0000_gender_presentation_to_feminine_metadata.json
    backward_0000_add_background_snow_edited.mp4
    backward_0000_add_background_snow_metadata.json
    backward_0000_lighting_change_to_evening_edited.mp4
    backward_0000_lighting_change_to_evening_metadata.json
  down/
    down_0000_costume_change_to_labcoat_edited.mp4
    down_0000_costume_change_to_labcoat_metadata.json
    ... (同様に5本)
  forward/
    ... (5本)
  grab/
    ... (5本)
  left/
    ... (5本)
  release/
    ... (5本)
  right/
    ... (5本)
  up/
    ... (5本)

合計: 40本の編集済み動画 + 40個のメタデータファイル
```

### アップスケール後（outputs/）

```
outputs/
  backward/
    backward_0000_costume_change_to_labcoat_upscaled.mp4
    backward_0000_background_change_to_office_upscaled.mp4
    backward_0000_gender_presentation_to_feminine_upscaled.mp4
    backward_0000_add_background_snow_upscaled.mp4
    backward_0000_lighting_change_to_evening_upscaled.mp4
  ... (他のクラスも同様)

合計: 40本のアップスケール動画
```

## 💡 実際のケーススタディ

### ケース 1: 少数の動画でテスト

```
入力:
  - 3クラス × 2本ずつ = 6本
  - プロンプト: 5個

生成:
  6本 × 5プロンプト = 30本
```

**実行例**:

```bash
# 最大30本生成される
uv run python run_generate_edits.py
```

### ケース 2: 大量の動画でデータ拡張

```
入力:
  - 10クラス × 100本ずつ = 1,000本
  - プロンプト: 5個

生成:
  1,000本 × 5プロンプト = 5,000本
```

**実行例（制限あり）**:

```bash
# 5,000本は多すぎるので500本に制限
uv run python run_generate_edits.py --max-videos 500
```

### ケース 3: 現実的な機械学習データセット

```
入力:
  - 20クラス（ジェスチャー認識）
  - 各クラス50本
  - 合計1,000本
  - プロンプト: 6個

全組み合わせ:
  1,000本 × 6プロンプト = 6,000本

実際の生成（制限付き）:
  --max-videos 2000 で実行
  → 6,000通りからランダムに2,000本生成
```

## 🎯 組み合わせの仕組み

### 1 対多の関係

```
1本の入力動画 → N個のプロンプト → N本の編集済み動画

例:
forward_0000.mp4
  → costume_change_to_labcoat → forward_0000_costume_change_to_labcoat_edited.mp4
  → background_change_to_office → forward_0000_background_change_to_office_edited.mp4
  → gender_presentation_to_feminine → forward_0000_gender_presentation_to_feminine_edited.mp4
  → add_background_snow → forward_0000_add_background_snow_edited.mp4
  → lighting_change_to_evening → forward_0000_lighting_change_to_evening_edited.mp4
```

### すべての組み合わせ

システムは**すべての動画**と**すべてのプロンプト**の組み合わせを生成します：

```
for each class in classes:
    for each video in class:
        for each prompt in prompts:
            generate: video × prompt
```

## 📊 スケーリング例

### 動画数が増えた場合

| 動画数 | プロンプト数 | 生成動画数 | 処理時間（概算） |
| ------ | ------------ | ---------- | ---------------- |
| 10     | 5            | 50         | 2.5 時間         |
| 50     | 5            | 250        | 12.5 時間        |
| 100    | 5            | 500        | 25 時間          |
| 500    | 5            | 2,500      | 125 時間         |

※ 処理時間は 1 動画 ×1 プロンプトあたり約 3 分で計算

### プロンプト数が増えた場合

| 動画数 | プロンプト数 | 生成動画数 |
| ------ | ------------ | ---------- |
| 100    | 3            | 300        |
| 100    | 5            | 500        |
| 100    | 10           | 1,000      |
| 100    | 20           | 2,000      |

## 🔧 制限機能の使い方

### --max-videos オプション

全組み合わせが多すぎる場合、ランダムサンプリングで制限できます：

```bash
# 例: 全組み合わせが5,000本ある場合

# 500本だけ生成
uv run python run_generate_edits.py --max-videos 500

# 1,000本生成（異なるランダムシード）
uv run python run_generate_edits.py --max-videos 1000 --random-seed 123
```

### サンプリングのロジック

```python
# 全タスクのリスト
all_tasks = []
for class_name, videos in class_videos.items():
    for video_path in videos:
        for prompt_data in prompts:
            all_tasks.append({
                "class_name": class_name,
                "video_path": video_path,
                "prompt_data": prompt_data,
            })

# ランダムサンプリング
if max_videos < len(all_tasks):
    import random
    random.seed(random_seed)
    all_tasks = random.sample(all_tasks, max_videos)
```

## 💾 ストレージ計算

### 必要なディスク容量

```
編集済み動画（832x480）: 約5-10MB/本
アップスケール後（元の解像度）: 約20-40MB/本
メタデータ: 約1KB/本（無視できる）
```

**例**:

```
1,000本の動画を処理する場合:

Lucy Edit出力（lucy_outputs/）:
  1,000本 × 7.5MB = 約7.5GB

アップスケール後（outputs/）:
  1,000本 × 30MB = 約30GB

合計: 約37.5GB
```

## 🎓 実用的な使い方

### 段階的な生成

```bash
# ステップ1: 少数でテスト（10本）
uv run python run_generate_edits.py --max-videos 10

# ステップ2: 結果を確認
ls lucy_outputs/*/

# ステップ3: プロンプトを調整（prompts.json編集）

# ステップ4: 本番実行（1,000本）
uv run python run_generate_edits.py --max-videos 1000
```

### クラスバランスの考慮

`--max-videos`でランダムサンプリングすると、各クラスから均等に選ばれるわけではありません。
完全にランダムなので、特定のクラスに偏る可能性があります。

**バランスを保ちたい場合**は、クラスごとに個別実行：

```bash
# 各クラスから100本ずつ生成
for class in backward down forward grab left release right up; do
    # 各クラスの動画だけを一時的に別フォルダに
    mkdir -p temp_inputs/$class
    cp inputs/$class/* temp_inputs/$class/

    # そのクラスだけ処理
    uv run python main.py batch-generate-edits \
        temp_inputs/ prompts.json lucy_outputs/ \
        --max-videos 100
done
```

## 📌 まとめ

1. **1 本の動画** → **N 個のプロンプト** → **N 本の編集済み動画**
2. **生成数** = **動画総数 × プロンプト数**
3. **制限機能**で大量データからランダムサンプリング可能
4. **段階的実行**で結果確認しながら進められる

---

**作成日**: 2025 年 10 月 23 日  
**バージョン**: 1.0.0
