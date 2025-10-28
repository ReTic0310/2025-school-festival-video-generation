# 📦 クラス別バッチ処理ガイド

複数のクラスに分類された動画を一括処理する方法を説明します。

## 🎯 用途

機械学習の学習データを拡張する際、クラスごとに分類された動画に対して複数の編集パターンを適用し、データを増やすことができます。

## 📁 フォルダ構造

### 入力

```
inputs/
├── hold/              # クラス1
│   ├── hold_0000.mp4
│   ├── hold_0001.mp4
│   └── hold_0002.mp4
├── wave/              # クラス2
│   ├── wave_0000.mp4
│   └── wave_0001.mp4
└── clap/              # クラス3
    ├── clap_0000.mp4
    ├── clap_0001.mp4
    └── clap_0002.mp4
```

### 出力（自動生成）

`prompts.json` に 6 個のプロンプトが定義されている場合：

```
outputs/
├── hold/
│   ├── hold_0000_costume_change_traditional_upscaled.mp4
│   ├── hold_0000_character_replace_robot_upscaled.mp4
│   ├── hold_0000_scene_transform_cyberpunk_upscaled.mp4
│   ├── hold_0000_costume_change_superhero_upscaled.mp4
│   ├── hold_0000_scene_transform_fantasy_forest_upscaled.mp4
│   ├── hold_0000_character_replace_anime_style_upscaled.mp4
│   ├── hold_0001_costume_change_traditional_upscaled.mp4
│   ├── hold_0001_character_replace_robot_upscaled.mp4
│   └── ... (各動画につき6個の編集版)
├── wave/
│   ├── wave_0000_costume_change_traditional_upscaled.mp4
│   ├── wave_0000_character_replace_robot_upscaled.mp4
│   └── ...
└── clap/
    ├── clap_0000_costume_change_traditional_upscaled.mp4
    ├── clap_0000_character_replace_robot_upscaled.mp4
    └── ...
```

## 🚀 実行方法

### 方法 1: 自動最適化モード（おすすめ！）

最も簡単な方法。VRAM を自動で最大限活用します。

```bash
# inputsフォルダに動画を配置
mkdir -p inputs/hold inputs/wave inputs/clap
cp ~/Videos/hold/*.mp4 inputs/hold/
cp ~/Videos/wave/*.mp4 inputs/wave/
cp ~/Videos/clap/*.mp4 inputs/clap/

# 一括処理を実行（全組み合わせ生成）
uv run python run_batch.py

# 最大生成数を制限（例: 100個まで）
uv run python run_batch.py --max-videos 100

# シード値を指定して再現性を確保
uv run python run_batch.py --max-videos 100 --random-seed 123
```

このコマンドは：

1. `inputs/` 内の全クラスフォルダを自動検出
2. VRAM 容量を確認し、最適な batch_size を設定
3. 全動画 × 全プロンプトの組み合わせを処理（または最大数まで）
4. `outputs/` に入力と同じフォルダ構造で出力

### 方法 2: 手動で設定を指定

```bash
# 基本的な使用方法（全組み合わせ生成）
uv run python main.py batch-process inputs/ prompts.json outputs/

# batch_sizeを指定（VRAMフル活用）
uv run python main.py batch-process inputs/ prompts.json outputs/ --batch-size 9

# 最大生成数を制限
uv run python main.py batch-process inputs/ prompts.json outputs/ --max-videos 100

# フレーム数と最大生成数を指定
uv run python main.py batch-process inputs/ prompts.json outputs/ --batch-size 9 --num-frames 49 --max-videos 50

# シード値を指定（再現性確保）
uv run python main.py batch-process inputs/ prompts.json outputs/ --max-videos 100 --random-seed 123
```

## 📊 処理量の計算

**計算式**: `動画数 × プロンプト数 = 生成される動画総数`

**例 1: 全組み合わせ生成（デフォルト）**:

- クラス数: 3 (hold, wave, clap)
- 各クラスの動画数: 10 個
- 合計動画数: 30 個
- プロンプト数: 6 個
- **生成される動画総数**: 30 × 6 = **180 個**

**例 2: 最大生成数制限**:

- 全組み合わせ: 180 個
- 最大生成数: 100 個
- **実際に生成**: ランダムに選ばれた **100 個**

### 最大生成数の選び方

| 全組み合わせ | 推奨最大数                 | 理由                   |
| ------------ | -------------------------- | ---------------------- |
| ~50 個       | 全組み合わせ               | 少量なので全て生成     |
| 50~200 個    | 全組み合わせ または 50~100 | 時間と必要性に応じて   |
| 200~500 個   | 100~200                    | 処理時間を考慮         |
| 500 個以上   | 200~300                    | 代表的なサンプルで十分 |

## ⏱️ 処理時間の目安

| GPU         | VRAM | batch_size | 1 動画あたり（6 プロンプト） | 30 動画の合計 |
| ----------- | ---- | ---------- | ---------------------------- | ------------- |
| RTX 4090    | 24GB | 9          | 30-60 分                     | 15-30 時間    |
| RTX 3090    | 24GB | 9          | 40-80 分                     | 20-40 時間    |
| A100        | 40GB | 16         | 20-40 分                     | 10-20 時間    |
| H100        | 80GB | 20         | 15-30 分                     | 7.5-15 時間   |
| RTX 3080 Ti | 12GB | 3          | 60-120 分※                   | 30-60 時間    |

※ 時間的整合性なし

## 💡 効率的な使い方

### 1. 段階的テスト

最初は少数の動画でテストしてから本番実行：

```bash
# テスト用に1クラス1動画だけ配置
mkdir -p inputs/test_class
cp ~/Videos/sample.mp4 inputs/test_class/

# 少数で テスト（例: 10個だけ生成）
uv run python run_batch.py --max-videos 10

# 結果を確認して問題なければ本番
uv run python run_batch.py
```

### 2. プロンプトの絞り込み

最初は 1-2 個のプロンプトでテストし、良い結果が得られたら全プロンプトで実行：

```json
{
  "edit_prompts": [
    {
      "id": "test_costume",
      "prompt": "...",
      "negative_prompt": "..."
    }
    // 他のプロンプトは一時的にコメントアウトまたは削除
  ]
}
```

### 3. クラスごとに段階実行

全クラスを一度に処理するのではなく、クラスごとに分けて実行：

```bash
# クラス1のみ処理
mkdir -p inputs_temp/hold
cp inputs/hold/*.mp4 inputs_temp/hold/
uv run python main.py batch-process inputs_temp/ prompts.json outputs/
rm -rf inputs_temp

# クラス2のみ処理
mkdir -p inputs_temp/wave
cp inputs/wave/*.mp4 inputs_temp/wave/
uv run python main.py batch-process inputs_temp/ prompts.json outputs/
```

### 4. 夜間バッチ実行

長時間かかる処理は夜間に実行：

```bash
# nohupで実行（ターミナルを閉じても継続）
nohup uv run python run_batch.py --max-videos 200 > batch_log.txt 2>&1 &

# ログを確認
tail -f batch_log.txt

# 処理状況を確認
nvidia-smi
```

### 5. 最大生成数の活用

大量のデータがある場合、まずは少数で試してから増やす：

```bash
# ステップ1: 50個で試す
uv run python run_batch.py --max-videos 50

# 結果が良ければステップ2: 100個に増やす
uv run python run_batch.py --max-videos 100

# さらに増やす
uv run python run_batch.py --max-videos 200

# または全組み合わせ
uv run python run_batch.py
```

## 🔧 トラブルシューティング

### OOM（メモリ不足）エラー

**対処法**:

```bash
# batch_sizeを減らす
uv run python main.py batch-process inputs/ prompts.json outputs/ --batch-size 3

# num_framesを減らす
uv run python main.py batch-process inputs/ prompts.json outputs/ --batch-size 5 --num-frames 49
```

### 一部のクラスだけ処理したい

**方法 1**: 一時的に他のクラスフォルダを移動

```bash
# 処理したいクラスだけを残す
mv inputs/wave inputs_backup/
mv inputs/clap inputs_backup/

# 処理実行
uv run python run_batch.py

# 元に戻す
mv inputs_backup/* inputs/
```

**方法 2**: 新しい入力ディレクトリを作成

```bash
# 特定のクラスだけをコピー
mkdir -p inputs_subset/hold
cp inputs/hold/*.mp4 inputs_subset/hold/

# 処理実行
uv run python main.py batch-process inputs_subset/ prompts.json outputs/
```

### 途中で中断した場合

既に生成された動画は `outputs/` に残っているので、再実行すると続きから処理されます。

ただし、現在の実装では重複チェックがないため、同じ動画が再生成されます。
重複を避けたい場合は、既に生成済みの動画を別の場所に移動してください。

## 📈 データ拡張の例

### 例 1: ジェスチャー認識データセット

```
入力:
  inputs/
    gesture_01/ (10動画)
    gesture_02/ (10動画)
    gesture_03/ (10動画)
    ... (20クラス)

プロンプト: 6個

出力: 200動画 × 6 = 1200動画
```

### 例 2: アクション認識データセット

```
入力:
  inputs/
    walk/ (50動画)
    run/ (50動画)
    jump/ (50動画)
    sit/ (50動画)

プロンプト: 6個

出力: 200動画 × 6 = 1200動画
```

## 🎓 ベストプラクティス

1. **小規模テストから開始**

   - 1 クラス、1-2 動画でテスト
   - プロンプトも 1-2 個に絞る
   - 結果を確認してから本番実行

2. **フォルダ名は英数字のみ**

   - クラス名に日本語や特殊文字を使わない
   - 推奨: `class_01`, `gesture_wave` など

3. **動画ファイル名の規則性**

   - `class_0000.mp4`, `class_0001.mp4` のように連番
   - 出力ファイル名に元のファイル名が含まれるため

4. **VRAM 管理**

   - 他の GPU 使用アプリケーションを閉じる
   - 定期的に `nvidia-smi` で確認

5. **バックアップ**
   - 処理前に元の動画をバックアップ
   - 出力結果も定期的にバックアップ

## 🔗 関連コマンド

```bash
# 通常の単一動画処理
uv run python main.py process inputs/video.mp4 prompts.json outputs/

# VRAM最適化の単一動画処理
uv run python run_optimal.py inputs/video.mp4

# クラス別バッチ処理（手動）
uv run python main.py batch-process inputs/ prompts.json outputs/ --batch-size 9

# クラス別バッチ処理（自動最適化）
uv run python run_batch.py
```

---

**まとめ**:

1. 動画を `inputs/クラス名/` に配置
2. `uv run python run_batch.py` を実行
3. `outputs/クラス名/` に結果が生成される

クラスごとのフォルダ構造を維持しながら、全動画を一括処理できます！
