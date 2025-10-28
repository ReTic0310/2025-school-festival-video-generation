#!/usr/bin/env python3
"""
編集済み動画をSeedVR2でアップスケールする便利スクリプト

使用方法:
  python run_upscale.py
  
フォルダ構造:
  lucy_outputs/
    class1/
      video1_prompt1_edited.mp4
      video1_prompt1_metadata.json
      video2_prompt1_edited.mp4
      video2_prompt1_metadata.json
    class2/
      video1_prompt1_edited.mp4
      video1_prompt1_metadata.json
  
  ↓ 処理後
  
  outputs/
    class1/
      video1_prompt1_upscaled.mp4
      video2_prompt1_upscaled.mp4
    class2/
      video1_prompt1_upscaled.mp4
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


def count_edited_videos_in_classes(input_dir: str) -> dict:
    """クラスごとの編集済み動画数をカウント"""
    class_counts = {}
    
    input_path = Path(input_dir)
    if not input_path.exists():
        return {}
    
    for class_dir in input_path.iterdir():
        if not class_dir.is_dir():
            continue
        
        video_count = sum(1 for f in class_dir.iterdir() 
                         if f.is_file() and f.name.endswith('_edited.mp4'))
        
        if video_count > 0:
            class_counts[class_dir.name] = video_count
    
    return class_counts


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="SeedVR2 アップスケール（バッチ処理）",
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        default="lucy_outputs",
        help="入力ディレクトリ（デフォルト: lucy_outputs）",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="outputs",
        help="出力ディレクトリ（デフォルト: outputs）",
    )
    
    args = parser.parse_args()
    
    input_dir = args.input_dir
    output_dir = args.output_dir
    
    print("="*60)
    print("SeedVR2 アップスケール（VRAMフル活用モード）")
    print("="*60)
    
    # 入力ディレクトリの確認
    if not os.path.exists(input_dir):
        print(f"\n❌ エラー: 入力ディレクトリが見つかりません: {input_dir}")
        print("\n先にLucy Editで編集動画を生成してください:")
        print("  uv run python run_generate_edits.py")
        sys.exit(1)
    
    # クラスごとの編集済み動画数を確認
    class_counts = count_edited_videos_in_classes(input_dir)
    
    if not class_counts:
        print(f"\n❌ エラー: {input_dir} に編集済み動画（*_edited.mp4）が見つかりません")
        print("\n先にLucy Editで編集動画を生成してください:")
        print("  uv run python run_generate_edits.py")
        sys.exit(1)
    
    total_videos = sum(class_counts.values())
    
    print(f"\n検出された編集済み動画:")
    print(f"  クラス数: {len(class_counts)}")
    for class_name, count in sorted(class_counts.items()):
        print(f"    - {class_name}: {count}個")
    print(f"  合計: {total_videos}個の編集済み動画")
    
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
    
    if batch_size < 5:
        print(f"\n⚠️ 警告: batch_size={batch_size}では時間的整合性が無効化される可能性があります")
        print("品質を優先する場合は、より強力なGPUの使用を推奨します")
    
    # 処理時間の推定
    avg_time_per_video = 5 if total_vram >= 24 else 10  # 分
    estimated_time = total_videos * avg_time_per_video
    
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
        "uv", "run", "python", "main.py", "batch-upscale",
        input_dir,
        output_dir,
        "--batch-size", str(batch_size),
    ]
    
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
                output_files = [f for f in os.listdir(class_output_dir) if f.endswith('_upscaled.mp4')]
                print(f"  {class_name}/: {len(output_files)}個のアップスケール動画")
        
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


