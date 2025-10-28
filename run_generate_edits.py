#!/usr/bin/env python3
"""
Lucy Editで編集動画を生成する便利スクリプト

使用方法:
  python run_generate_edits.py
  
フォルダ構造:
  inputs/
    class1/
      video1.mp4
      video2.mp4
    class2/
      video1.mp4
  
  ↓ 処理後
  
  lucy_outputs/
    class1/
      video1_prompt1_edited.mp4
      video1_prompt1_metadata.json
      video1_prompt2_edited.mp4
      video1_prompt2_metadata.json
      video2_prompt1_edited.mp4
      video2_prompt1_metadata.json
    class2/
      video1_prompt1_edited.mp4
      video1_prompt1_metadata.json
"""

import sys
import os
import subprocess
import torch
from pathlib import Path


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
        description="Lucy Edit 編集動画生成（バッチ処理）",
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
    parser.add_argument(
        "--num-frames",
        type=int,
        default=None,
        help="フレーム数（デフォルト: 入力動画と同じ）",
    )
    
    args = parser.parse_args()
    
    input_dir = "inputs"
    output_dir = "lucy_outputs"
    prompts_json = "prompts.json"
    max_videos = args.max_videos
    random_seed = args.random_seed
    num_frames = args.num_frames
    
    print("="*60)
    print("Lucy Edit 編集動画生成")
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
        print(f"  生成される編集動画総数: {total_possible}個（全組み合わせ）")
    
    # VRAM情報の取得
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        total_vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        
        print(f"\nGPU情報:")
        print(f"  GPU: {gpu_name}")
        print(f"  総VRAM: {total_vram:.1f} GB")
    else:
        print("\n⚠️ 警告: CUDAが利用できません")
    
    print(f"\n設定:")
    if num_frames is None:
        print(f"  num_frames: 自動（入力動画と同じフレーム数）")
    else:
        print(f"  num_frames: {num_frames}")
    print(f"  出力ディレクトリ: {output_dir}/")
    
    # 処理時間の推定
    avg_time_per_video_per_prompt = 3  # 分（Lucy Editのみ）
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
        "uv", "run", "python", "main.py", "batch-generate-edits",
        input_dir,
        prompts_json,
        output_dir,
    ]
    
    if num_frames is not None:
        cmd.extend(["--num-frames", str(num_frames)])
    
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
                output_files = [f for f in os.listdir(class_output_dir) if f.endswith('_edited.mp4')]
                print(f"  {class_name}/: {len(output_files)}個の編集済み動画")
        
        print("\n次のステップ:")
        print("  編集済み動画をアップスケールするには:")
        print(f"    uv run python run_upscale.py")
        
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


