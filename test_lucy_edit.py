#!/usr/bin/env python3
"""
Lucy Edit モデルのロードテスト

使用方法:
  uv run python test_lucy_edit.py
"""

import sys


def test_imports():
    """必要なモジュールがインポートできるか確認"""
    print("=" * 60)
    print("1. インポートテスト")
    print("=" * 60)
    
    try:
        import torch
        print(f"✓ torch {torch.__version__}")
        print(f"  CUDA利用可能: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  GPU: {torch.cuda.get_device_name(0)}")
    except ImportError as e:
        print(f"❌ torch のインポートに失敗: {e}")
        return False
    
    try:
        import diffusers
        print(f"✓ diffusers {diffusers.__version__}")
    except ImportError as e:
        print(f"❌ diffusers のインポートに失敗: {e}")
        return False
    
    try:
        from diffusers import LucyEditPipeline, AutoencoderKLWan
        print("✓ LucyEditPipeline")
        print("✓ AutoencoderKLWan")
    except ImportError as e:
        print(f"❌ Lucy Edit コンポーネントのインポートに失敗: {e}")
        print("\n解決方法:")
        print("  uv add --force 'diffusers @ git+https://github.com/huggingface/diffusers'")
        return False
    
    try:
        from diffusers.utils import load_video, export_to_video
        print("✓ diffusers.utils (load_video, export_to_video)")
    except ImportError as e:
        print(f"❌ diffusers.utils のインポートに失敗: {e}")
        return False
    
    print("\n✓ 全てのインポートが成功しました\n")
    return True


def test_model_load():
    """モデルがロードできるか確認"""
    print("=" * 60)
    print("2. モデルロードテスト")
    print("=" * 60)
    
    try:
        import torch
        from diffusers import LucyEditPipeline, AutoencoderKLWan
        
        model_id = "decart-ai/Lucy-Edit-Dev"
        device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"\nモデルID: {model_id}")
        print(f"デバイス: {device}")
        print("\n⏳ モデルをロード中...")
        print("（初回は数分かかります。Hugging Face Hubからダウンロードされます）\n")
        
        # VAEをロード
        print("  [1/2] VAE (AutoencoderKLWan) をロード中...")
        vae = AutoencoderKLWan.from_pretrained(
            model_id,
            subfolder="vae",
            torch_dtype=torch.float32,
        )
        print("  ✓ VAE ロード完了")
        
        # パイプラインをロード
        print("  [2/2] LucyEditPipeline をロード中...")
        pipe = LucyEditPipeline.from_pretrained(
            model_id,
            vae=vae,
            torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32,
        )
        pipe.to(device)
        print("  ✓ パイプライン ロード完了")
        
        print("\n✓ モデルのロードが成功しました！")
        print("\n次のステップ:")
        print("  1. 動画を inputs/ フォルダに配置")
        print("  2. prompts.json を編集")
        print("  3. uv run python run_batch.py を実行")
        
        return True
        
    except Exception as e:
        print(f"\n❌ モデルのロードに失敗: {e}")
        print("\nよくある原因:")
        print("  1. インターネット接続が必要（初回ダウンロード）")
        print("  2. VRAM不足（最低18GB推奨）")
        print("  3. diffusersのバージョンが古い")
        print("\n解決方法:")
        print("  uv add --force 'diffusers @ git+https://github.com/huggingface/diffusers'")
        return False


def main():
    print("\n" + "=" * 60)
    print("Lucy Edit モデルテスト")
    print("=" * 60 + "\n")
    
    # インポートテスト
    if not test_imports():
        print("\n❌ インポートテストに失敗しました")
        sys.exit(1)
    
    # モデルロードテスト
    if not test_model_load():
        print("\n❌ モデルロードテストに失敗しました")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✓ 全てのテストが成功しました！")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()

