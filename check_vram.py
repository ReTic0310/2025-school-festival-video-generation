"""VRAM情報を確認するスクリプト"""

import torch

if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    total_vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    
    print(f"GPU: {gpu_name}")
    print(f"総VRAM: {total_vram:.1f} GB")
    
    # VRAMに応じた推奨設定
    if total_vram >= 48:
        print("\n🚀 推奨設定（超高速・最高品質）:")
        print("  SeedVR2モデル: 7B FP16")
        print("  batch_size: 20")
        print("  num_frames: 81")
        print("\n実行例:")
        print("  uv run python main.py process inputs/video.mp4 prompts.json outputs/ --batch-size 20")
        
    elif total_vram >= 24:
        print("\n🚀 推奨設定（高速・高品質）:")
        print("  SeedVR2モデル: 3B FP8 または 7B FP16")
        print("  batch_size: 9-12")
        print("  num_frames: 81")
        print("\n実行例:")
        print("  uv run python main.py process inputs/video.mp4 prompts.json outputs/ --batch-size 9")
        
    elif total_vram >= 18:
        print("\n🚀 推奨設定（標準品質）:")
        print("  SeedVR2モデル: 3B FP8")
        print("  batch_size: 5-7")
        print("  num_frames: 81")
        print("\n実行例:")
        print("  uv run python main.py process inputs/video.mp4 prompts.json outputs/ --batch-size 7")
        
    else:
        print(f"\n⚠️ 警告: VRAM {total_vram:.1f}GB は推奨値（18GB以上）を下回っています")
        print("推奨設定（低VRAM）:")
        print("  batch_size: 3-5")
        print("  num_frames: 49")
        print("\n実行例:")
        print("  uv run python main.py process inputs/video.mp4 prompts.json outputs/ --batch-size 3 --num-frames 49")
else:
    print("❌ CUDAが利用できません")
    print("GPUとCUDAドライバーを確認してください")

