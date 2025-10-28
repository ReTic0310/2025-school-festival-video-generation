#!/usr/bin/env python3
"""
VRAMを最大限活用して動画処理を実行するスクリプト

使用方法:
  python run_optimal.py <入力動画>
  
例:
  python run_optimal.py inputs/dance.mp4
"""

import sys
import os
import subprocess
import torch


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


def main():
    if len(sys.argv) < 2:
        print("使用方法: python run_optimal.py <入力動画>")
        print("例: python run_optimal.py inputs/dance.mp4")
        sys.exit(1)
    
    input_video = sys.argv[1]
    
    if not os.path.exists(input_video):
        print(f"❌ エラー: 入力動画が見つかりません: {input_video}")
        sys.exit(1)
    
    # VRAM情報の取得
    if not torch.cuda.is_available():
        print("❌ エラー: CUDAが利用できません")
        print("GPUとCUDAドライバーを確認してください")
        sys.exit(1)
    
    gpu_name = torch.cuda.get_device_name(0)
    total_vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    
    print("="*60)
    print("VRAMフル活用モード")
    print("="*60)
    print(f"GPU: {gpu_name}")
    print(f"総VRAM: {total_vram:.1f} GB")
    
    # 最適なbatch_sizeを決定
    batch_size = get_optimal_batch_size(total_vram)
    
    print(f"\n最適化設定:")
    print(f"  batch_size: {batch_size}")
    print(f"  num_frames: 81")
    
    if batch_size < 5:
        print(f"\n⚠️ 警告: batch_size={batch_size}では時間的整合性が無効化されます")
        print("品質を優先する場合は、より強力なGPUの使用を推奨します")
    
    # プロンプトファイルと��力ディレクトリの確認
    prompts_json = "prompts.json"
    output_dir = "outputs"
    
    if not os.path.exists(prompts_json):
        print(f"\n❌ エラー: {prompts_json} が見つかりません")
        sys.exit(1)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # コマンドを構築
    cmd = [
        "uv", "run", "python", "main.py", "process",
        input_video,
        prompts_json,
        output_dir,
        "--batch-size", str(batch_size),
        "--num-frames", "81",
    ]
    
    print(f"\n実行コマンド:")
    print(f"  {' '.join(cmd)}")
    print("\n処理を開始します...")
    print("="*60 + "\n")
    
    # 実行
    try:
        result = subprocess.run(cmd, check=True)
        
        print("\n" + "="*60)
        print("✅ 処理が完了しました！")
        print(f"出力ディレクトリ: {output_dir}/")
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

