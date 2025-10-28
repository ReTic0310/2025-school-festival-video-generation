"""環境構築スクリプト"""

import os
import sys
import subprocess
from pathlib import Path


def check_virtual_env():
    """仮想環境が有効化されているか確認"""
    # uvは自動的に仮想環境を管理するため、基本的にチェックは不要
    # ただし、念のため確認
    in_venv = sys.prefix != sys.base_prefix
    
    if in_venv:
        print("✓ 仮想環境が有効化されています")
        print(f"  Python: {sys.executable}")
        print(f"  Prefix: {sys.prefix}")
    else:
        print("⚠ 仮想環境が検出されません（uvを使用する場合は通常問題ありません）")
    
    return True


def run_uv_command(args):
    """uvコマンドを実行"""
    cmd = ["uv"] + args
    print(f"\n実行中: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"エラー: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        return False
    except FileNotFoundError:
        print("エラー: uvコマンドが見つかりません")
        print("uvをインストールしてください: https://docs.astral.sh/uv/")
        return False


def install_dependencies():
    """依存関係をインストール"""
    print("\n" + "="*60)
    print("依存関係のインストール")
    print("="*60)
    
    # uv syncを実行（pyproject.tomlから全依存関係をインストール）
    print("\n[1/1] 全パッケージをインストール中...")
    if not run_uv_command(["sync"]):
        print("❌ 依存関係のインストールに失敗しました")
        return False
    
    print("\n✓ 全ての依存関係のインストールが完了しました")
    return True


def clone_seedvr2_repo():
    """SeedVR2リポジトリをクローン"""
    print("\n" + "="*60)
    print("SeedVR2リポジトリのセットアップ")
    print("="*60)
    
    repo_url = "https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler.git"
    repo_dir = "ComfyUI-SeedVR2_VideoUpscaler"
    
    if os.path.exists(repo_dir):
        print(f"✓ {repo_dir} は既に存在します")
        print("  スキップします（再インストールする場合はディレクトリを削除してください）")
        return True
    
    print(f"\nクローン中: {repo_url}")
    try:
        result = subprocess.run(
            ["git", "clone", repo_url],
            check=True,
            capture_output=True,
            text=True,
        )
        print(result.stdout)
        print(f"✓ {repo_dir} のクローンが完了しました")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ リポジトリのクローンに失敗: {e}")
        print(f"stderr: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ gitコマンドが見つかりません")
        print("gitをインストールしてください")
        return False


def verify_installation():
    """インストールを確認"""
    print("\n" + "="*60)
    print("インストール確認")
    print("="*60)
    
    checks = []
    
    # PyTorchの確認
    print("\n[1/4] PyTorchの確認...")
    try:
        import torch
        print(f"  ✓ PyTorch {torch.__version__}")
        print(f"  CUDA利用可能: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  CUDA Version: {torch.version.cuda}")
            print(f"  GPU: {torch.cuda.get_device_name(0)}")
            vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"  VRAM: {vram_gb:.1f} GB")
        checks.append(True)
    except ImportError as e:
        print(f"  ❌ PyTorchのインポートに失敗: {e}")
        checks.append(False)
    
    # diffusersの確認
    print("\n[2/4] diffusersの確認...")
    try:
        import diffusers
        print(f"  ✓ diffusers {diffusers.__version__}")
        
        # Lucy Editの確認
        try:
            from diffusers import LucyEditPipeline, AutoencoderKLWan
            print("  ✓ LucyEditPipeline が利用可能")
            print("  ✓ AutoencoderKLWan が利用可能")
            checks.append(True)
        except ImportError as e:
            print(f"  ❌ LucyEditPipeline または AutoencoderKLWan が見つかりません: {e}")
            print("  diffusersのgit版を再インストールしてください:")
            print("  uv add --force 'diffusers @ git+https://github.com/huggingface/diffusers'")
            checks.append(False)
    except ImportError as e:
        print(f"  ❌ diffusersのインポートに失敗: {e}")
        checks.append(False)
    
    # その他の主要パッケージ
    print("\n[3/4] その他のパッケージの確認...")
    packages = [
        "transformers",
        "accelerate",
        "cv2",
        "av",
        "einops",
        "omegaconf",
        "safetensors",
        "huggingface_hub",
        "PIL",
        "imageio",
        "ftfy",
    ]
    
    all_ok = True
    for pkg in packages:
        try:
            if pkg == "cv2":
                import cv2
                print(f"  ✓ opencv-python")
            elif pkg == "PIL":
                import PIL
                print(f"  ✓ pillow")
            else:
                module = __import__(pkg)
                print(f"  ✓ {pkg}")
        except ImportError:
            print(f"  ❌ {pkg} が見つかりません")
            all_ok = False
    
    checks.append(all_ok)
    
    # FFmpegの確認
    print("\n[4/5] FFmpegの確認...")
    try:
        import subprocess
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  ✓ FFmpeg インストール済み")
            print(f"    {version_line}")
            checks.append(True)
        else:
            print("  ❌ FFmpeg が見つかりません")
            print("  インストール方法:")
            print("    ./install_ffmpeg.sh を実行")
            print("    または: sudo apt-get install ffmpeg")
            checks.append(False)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("  ❌ FFmpeg が見つかりません")
        print("  インストール方法:")
        print("    ./install_ffmpeg.sh を実行")
        print("    または: sudo apt-get install ffmpeg")
        checks.append(False)
    
    # SeedVR2リポジトリの確認
    print("\n[5/5] SeedVR2リポジトリの確認...")
    if os.path.exists("ComfyUI-SeedVR2_VideoUpscaler"):
        print("  ✓ ComfyUI-SeedVR2_VideoUpscaler")
        checks.append(True)
    else:
        print("  ❌ ComfyUI-SeedVR2_VideoUpscaler が見つかりません")
        checks.append(False)
    
    # 結果
    print("\n" + "="*60)
    if all(checks):
        print("✓ 全ての確認が完了しました！")
        print("\n次のステップ:")
        print("  1. プロンプトJSONファイルを編集（prompts.json）")
        print("  2. 動画処理を実行:")
        print("     uv run python main.py process <入力動画> prompts.json <出力ディレクトリ>")
        return True
    else:
        print("❌ 一部の確認に失敗しました")
        print("上記のエラーメッセージを確認して、必要な修正を行ってください")
        return False


def main():
    """メイン処理"""
    print("="*60)
    print("Lucy Edit + SeedVR2 環境構築")
    print("="*60)
    
    # 仮想環境の確認
    check_virtual_env()
    
    # 依存関係のインストール
    if not install_dependencies():
        print("\n環境構築に失敗しました")
        sys.exit(1)
    
    # SeedVR2リポジトリのクローン
    if not clone_seedvr2_repo():
        print("\n環境構築に失敗しました")
        sys.exit(1)
    
    # インストール確認
    if not verify_installation():
        print("\n環境構築は完了しましたが、一部の確認に失敗しました")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("環境構築が完了しました！")
    print("="*60)


if __name__ == "__main__":
    main()

