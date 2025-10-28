# 🎯 最大生成数制限ガイド

## 概要

デフォルトでは**全ての組み合わせ**（全動画 × 全プロンプト）が生成されますが、`--max-videos` オプションで最大生成数を制限できます。

制限した場合、全組み合わせからランダムに選択して生成します。

## 🔄 動作の違い

### デフォルト（全組み合わせ生成）

```bash
uv run python run_batch.py
```

**動作**:

- 入力: 30 動画、6 プロンプト
- 生成: 30 × 6 = **180 個全て**
- 各動画につき、全プロンプトを適用

### 最大数制限

```bash
uv run python run_batch.py --max-videos 100
```

**動作**:

- 入力: 30 動画、6 プロンプト
- 全組み合わせ: 180 個
- 生成: ランダムに選ばれた **100 個**
- 動画とプロンプトの組み合わせがランダムに選択される

## 📊 具体例

### 例 1: 少量データ

```
入力:
  inputs/
    class_a/ (5動画)
    class_b/ (5動画)

プロンプト: 6個

全組み合わせ: 10動画 × 6プロンプト = 60個

推奨: 全組み合わせ生成
  uv run python run_batch.py
```

### 例 2: 中量データ

```
入力:
  inputs/
    class_a/ (20動画)
    class_b/ (20動画)
    class_c/ (20動画)

プロンプト: 6個

全組み合わせ: 60動画 × 6プロンプト = 360個

推奨: 100~200個に制限
  uv run python run_batch.py --max-videos 150
```

### 例 3: 大量データ

```
入力:
  inputs/
    class_a/ (100動画)
    class_b/ (100動画)
    class_c/ (100動画)

プロンプト: 6個

全組み合わせ: 300動画 × 6プロンプト = 1800個

推奨: 200~500個に制限
  uv run python run_batch.py --max-videos 300
```

## 🎲 ランダムサンプリング

### 仕組み

```python
# 全組み合わせを作成
all_tasks = [
  (video1, prompt1),
  (video1, prompt2),
  (video1, prompt3),
  ...,
  (video30, prompt6)
]

# ランダムに選択
selected_tasks = random.sample(all_tasks, max_videos)
```

### 再現性の確保

同じ結果を再現したい場合は、シード値を指定：

```bash
# シード値42で100個生成
uv run python run_batch.py --max-videos 100 --random-seed 42

# 同じシード値で再実行すると同じ組み合わせが選ばれる
uv run python run_batch.py --max-videos 100 --random-seed 42
```

## 💡 最大生成数の選び方

### ステップ 1: 全組み合わせ数を計算

```
全組み合わせ = 動画数 × プロンプト数
```

### ステップ 2: 目的に応じて決定

| 目的                     | 推奨設定              |
| ------------------------ | --------------------- |
| データの多様性を最大化   | 全組み合わせ          |
| 処理時間を短縮           | 50~200 個             |
| バランス型（品質と速度） | 全組み合わせの 50~70% |
| テスト・動作確認         | 10~50 個              |

### ステップ 3: 段階的に増やす

```bash
# ステップ1: 少数でテスト
uv run python run_batch.py --max-videos 10

# ステップ2: 中量で品質確認
uv run python run_batch.py --max-videos 50

# ステップ3: 本番
uv run python run_batch.py --max-videos 200

# または全組み合わせ
uv run python run_batch.py
```

## 🎯 推奨設定表

| 全組み合わせ | 推奨最大数              | 処理時間（24GB GPU） | 用途                 |
| ------------ | ----------------------- | -------------------- | -------------------- |
| ~50 個       | 全組み合わせ            | ~4 時間              | 全て生成             |
| 50~200 個    | 全組み合わせ または 100 | ~8 時間              | 状況に応じて         |
| 200~500 個   | 150~200                 | ~12 時間             | 処理時間を考慮       |
| 500~1000 個  | 200~300                 | ~15 時間             | 代表的なサンプル     |
| 1000 個以上  | 300~500                 | ~20 時間             | 必要最小限のサンプル |

## 📋 実行例

### 全組み合わせ生成

```bash
uv run python run_batch.py
```

### 100 個に制限

```bash
uv run python run_batch.py --max-videos 100
```

### 200 個、シード値指定

```bash
uv run python run_batch.py --max-videos 200 --random-seed 123
```

### 手動コマンド（詳細設定）

```bash
uv run python main.py batch-process inputs/ prompts.json outputs/ \
  --batch-size 9 \
  --max-videos 150 \
  --random-seed 42
```

## ⚠️ 注意点

### 1. ランダムサンプリングの偏り

最大数制限を使う場合、一部の動画やプロンプトが選ばれない可能性があります。

**対策**:

- シード値を変えて複数回実行
- 重要な組み合わせは個別に処理

### 2. クラス間のバランス

ランダムサンプリングでは、クラス間の生成数が不均等になる可能性があります。

**例**:

```
class_a: 20動画 → 生成数 45個
class_b: 10動画 → 生成数 35個
class_c: 10動画 → 生成数 20個
```

**対策**: 各クラスを個別に処理して均等に生成

### 3. 処理の中断

長時間処理の場合、途中で中断される可能性があります。

**対策**:

- 最大数を小さく設定して複数回実行
- nohup でバックグラウンド実行

## 🔍 確認方法

### 生成数の確認

実行前に表示される情報で確認：

```
検出された動画:
  クラス数: 3
    - class_a: 20個
    - class_b: 15個
    - class_c: 10個
  合計: 45個の動画
  プロンプト数: 6
  全組み合わせ: 270個
  最大生成数制限: 100個
  ランダムサンプリング: 有効（シード値: 42）
```

### 実行後の確認

```bash
# 生成された動画数を確認
find outputs/ -name "*.mp4" | wc -l

# クラスごとの生成数
for class in outputs/*/; do
  echo "$(basename $class): $(ls $class/*.mp4 | wc -l)個"
done
```

## 🎓 ベストプラクティス

1. **まずは小規模でテスト**

   ```bash
   uv run python run_batch.py --max-videos 10
   ```

2. **結果を確認してから拡大**

   ```bash
   uv run python run_batch.py --max-videos 50
   uv run python run_batch.py --max-videos 100
   ```

3. **時間に余裕があれば全組み合わせ**

   ```bash
   uv run python run_batch.py
   ```

4. **夜間に大量処理**
   ```bash
   nohup uv run python run_batch.py --max-videos 300 > log.txt 2>&1 &
   ```

## 🤔 よくある質問

### Q: デフォルトはどっち？

**A**: デフォルトは**全組み合わせ生成**です。`--max-videos` を指定しない限り、全ての組み合わせが生成されます。

### Q: ランダムじゃなく順番に処理したい

**A**: 現在はランダムサンプリングのみです。順番に処理したい場合は、`--max-videos` を使わずに全組み合わせで処理してください。

### Q: 特定の動画だけに全プロンプトを適用したい

**A**: 入力フォルダに特定の動画だけを配置してください：

```bash
mkdir -p inputs_subset/class_a
cp inputs/class_a/video_001.mp4 inputs_subset/class_a/
uv run python run_batch.py
```

### Q: 最大数を超えたらどうなる？

**A**: 全組み合わせからランダムに指定数だけ選択されます。最大数を超えて生成されることはありません。

---

**まとめ**:

- デフォルト: 全組み合わせ生成（最高の多様性）
- `--max-videos N`: N 個までランダムサンプリング（処理時間短縮）
- 段階的に増やすのが賢い使い方！
