#!/usr/bin/env python3
"""
クラスごとに分類された複数動画を一括処理（VRAMフル活用）

使用方法:
  python run_batch.py
  
フォルダ構造:
  inputs/
    class1/
      video1.mp4
      video2.mp4
    class2/
      video1.mp4
  
  ↓ 処理後
  
  outputs/
    class1/
      video1_prompt1_upscaled.mp4
      video1_prompt2_upscaled.mp4
      video2_prompt1_upscaled.mp4
      video2_prompt2_upscaled.mp4
    class2/
      video1_prompt1_upscaled.mp4
      video1_prompt2_upscaled.mp4
"""

import sys
import os
import subprocess
import torch
from pathlib import Path


def get_optimal_batch_size(vram_gb: float) -> int:
    """VRAMをフル活用するための最適なbatch_sizeを返す"""
    if vram_gb >= 48:
        return 20  # 48GB+: 最大パフォーマンス
    elif vram_gb >= 40:
        return 16  # 40GB: 高パフォーマンス
    elif vram_gb >= 32:
        return 12  # 32GB: 高パフォーマンス
    elif vram_gb >= 24:
        return 9   # 24GB: 標準高パフォーマンス
    elif vram_gb >= 20:
        return 7   # 20GB: 標準
    elif vram_gb >= 18:
        return 6   # 18GB: 最低推奨
    elif vram_gb >= 12:
        return 3   # 12GB: 低VRAM（時間的整合性なし）
    else:
        return 1   # <12GB: 最小設定


def count_videos_in_classes(input_dir: str) -> dict:
    """クラスごとの動画数をカウント"""
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    class_counts = {}
    
    input_path = Path(input_dir)
    if not input_path.exists():
        return {}
    
    for class_dir in input_path.iterdir():
        if not class_dir.is_dir():
            continue
        
        video_count = sum(1 for f in class_dir.iterdir() 
                         if f.is_file() and f.suffix.lower() in video_extensions)
        
        if video_count > 0:
            class_counts[class_dir.name] = video_count
    
    return class_counts


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="クラス別バッチ処理（VRAMフル活用モード）",
    )
    parser.add_argument(
        "--max-videos",
        type=int,
        default=None,
        help="最大生成動画数（デフォルト: 全組み合わせ生成）",
    )
    parser.add_argument(
        "--random-seed",
        type=int,
        default=42,
        help="ランダムサンプリングのシード値（デフォルト: 42）",
    )
    
    args = parser.parse_args()
    
    input_dir = "inputs"
    output_dir = "outputs"
    prompts_json = "prompts.json"
    max_videos = args.max_videos
    random_seed = args.random_seed
    
    print("="*60)
    print("クラス別バッチ処理（VRAMフル活用モード）")
    print("="*60)
    
    # 入力ディレクトリの確認
    if not os.path.exists(input_dir):
        print(f"\n❌ エラー: 入力ディレクトリが見つかりません: {input_dir}")
        print("\nフォルダ構造を作成してください:")
        print("  inputs/")
        print("    class1/")
        print("      video1.mp4")
        print("      video2.mp4")
        print("    class2/")
        print("      video1.mp4")
        sys.exit(1)
    
    # クラスごとの動画数を確認
    class_counts = count_videos_in_classes(input_dir)
    
    if not class_counts:
        print(f"\n❌ エラー: {input_dir} に動画ファイルが見つかりません")
        print("\nフォルダ構造を確認してください:")
        print("  inputs/")
        print("    class1/")
        print("      video1.mp4")
        sys.exit(1)
    
    total_videos = sum(class_counts.values())
    
    print(f"\n検出された動画:")
    print(f"  クラス数: {len(class_counts)}")
    for class_name, count in sorted(class_counts.items()):
        print(f"    - {class_name}: {count}個")
    print(f"  合計: {total_videos}個の動画")
    
    # プロンプトファイルの確認
    if not os.path.exists(prompts_json):
        print(f"\n❌ エラー: {prompts_json} が見つかりません")
        sys.exit(1)
    
    # プロンプト数をカウント
    import json
    with open(prompts_json, 'r', encoding='utf-8') as f:
        prompts_data = json.load(f)
        num_prompts = len(prompts_data.get('edit_prompts', []))
    
    print(f"  プロンプト数: {num_prompts}")
    
    total_possible = total_videos * num_prompts
    print(f"  全組み合わせ: {total_possible}個")
    
    if max_videos is not None and max_videos < total_possible:
        print(f"  最大生成数制限: {max_videos}個")
        print(f"  ランダムサンプリング: 有効（シード値: {random_seed}）")
    else:
        print(f"  生成される動画総数: {total_possible}個（全組み合わせ）")
    
    # VRAM情報の取得
    if not torch.cuda.is_available():
        print("\n❌ エラー: CUDAが利用できません")
        print("GPUとCUDAドライバーを確認してください")
        sys.exit(1)
    
    gpu_name = torch.cuda.get_device_name(0)
    total_vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    
    print(f"\nGPU情報:")
    print(f"  GPU: {gpu_name}")
    print(f"  総VRAM: {total_vram:.1f} GB")
    
    # 最適なbatch_sizeを決定
    batch_size = get_optimal_batch_size(total_vram)
    
    print(f"\n最適化設定:")
    print(f"  batch_size: {batch_size}")
    print(f"  num_frames: 81")
    
    if batch_size < 5:
        print(f"\n⚠️ 警告: batch_size={batch_size}では時間的整合性が無効化されます")
        print("品質を優先する場合は、より強力なGPUの使用を推奨します")
    
    # 処理時間の推定
    avg_time_per_video_per_prompt = 5 if total_vram >= 24 else 10  # 分
    actual_tasks = max_videos if (max_videos is not None and max_videos < total_possible) else total_possible
    estimated_time = actual_tasks * avg_time_per_video_per_prompt
    
    print(f"\n推定処理時間: 約{estimated_time}分（{estimated_time/60:.1f}時間）")
    
    # 確認
    print(f"\n{'='*60}")
    print("この設定で処理を開始しますか？")
    print("（処理を開始するにはEnterキーを押してください。中止するにはCtrl+Cを押してください）")
    try:
        input()
    except KeyboardInterrupt:
        print("\n\n処理を中止しました")
        sys.exit(0)
    
    # 出力ディレクトリを作成
    os.makedirs(output_dir, exist_ok=True)
    
    # コマンドを構築
    cmd = [
        "uv", "run", "python", "main.py", "batch-process",
        input_dir,
        prompts_json,
        output_dir,
        "--batch-size", str(batch_size),
        "--num-frames", "81",
    ]
    
    if max_videos is not None:
        cmd.extend(["--max-videos", str(max_videos)])
    
    if random_seed != 42:
        cmd.extend(["--random-seed", str(random_seed)])
    
    print(f"\n実行コマンド:")
    print(f"  {' '.join(cmd)}")
    print("\n処理を開始します...")
    print("="*60 + "\n")
    
    # 実行
    try:
        result = subprocess.run(cmd, check=True)
        
        print("\n" + "="*60)
        print("✅ 全ての処理が完了しました！")
        print(f"\n出力ディレクトリ: {output_dir}/")
        
        # 結果の概要を表示
        for class_name in class_counts.keys():
            class_output_dir = os.path.join(output_dir, class_name)
            if os.path.exists(class_output_dir):
                output_files = [f for f in os.listdir(class_output_dir) if f.endswith('.mp4')]
                print(f"  {class_name}/: {len(output_files)}個の動画")
        
        print("="*60)
        
    except subprocess.CalledProcessError as e:
        print("\n" + "="*60)
        print(f"❌ エラー: 処理中に問題が発生しました")
        print("="*60)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n処理が中断されました")
        sys.exit(1)


if __name__ == "__main__":
    main()

