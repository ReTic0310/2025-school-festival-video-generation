"""ユーティリティ関数"""

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional


def load_prompts(json_path: str) -> List[Dict[str, str]]:
    """
    JSONファイルからプロンプトを読み込む
    
    Args:
        json_path: プロンプトJSONファイルのパス
        
    Returns:
        プロンプトのリスト
        
    Raises:
        FileNotFoundError: ファイルが見つからない
        ValueError: JSON形式が不正
    """
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"プロンプトファイルが見つかりません: {json_path}")
    
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON形式が不正です: {e}")
    
    if "edit_prompts" not in data:
        raise ValueError("JSONに'edit_prompts'キーが見つかりません")
    
    prompts = data["edit_prompts"]
    
    # バリデーション
    for i, prompt in enumerate(prompts):
        if "id" not in prompt:
            raise ValueError(f"プロンプト{i}に'id'フィールドがありません")
        if "prompt" not in prompt:
            raise ValueError(f"プロンプト{i}に'prompt'フィールドがありません")
    
    return prompts


def get_vram_info() -> Dict[str, float]:
    """
    VRAM情報を取得する
    
    Returns:
        VRAMの総容量と使用可能容量（GB単位）
    """
    try:
        import torch
        if torch.cuda.is_available():
            total_vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            allocated = torch.cuda.memory_allocated(0) / (1024**3)
            reserved = torch.cuda.memory_reserved(0) / (1024**3)
            free = total_vram - reserved
            
            return {
                "total": total_vram,
                "allocated": allocated,
                "reserved": reserved,
                "free": free,
            }
        else:
            return {"total": 0, "allocated": 0, "reserved": 0, "free": 0}
    except Exception as e:
        print(f"VRAM情報の取得に失敗: {e}")
        return {"total": 0, "allocated": 0, "reserved": 0, "free": 0}


def recommend_batch_size(vram_gb: float) -> int:
    """
    VRAMサイズに基づいて推奨batch_sizeを返す
    
    Args:
        vram_gb: VRAM容量（GB）
        
    Returns:
        推奨batch_size（最小5）
    """
    if vram_gb >= 48:
        return 20
    elif vram_gb >= 24:
        return 9
    elif vram_gb >= 18:
        return 5
    else:
        print(f"警告: VRAM {vram_gb:.1f}GB は推奨スペック（18GB以上）を下回っています")
        return 5


def create_temp_path(base_name: str, suffix: str = ".mp4") -> str:
    """
    一時ファイルのパスを生成
    
    Args:
        base_name: ベース名
        suffix: ファイル拡張子
        
    Returns:
        一時ファイルのパス
    """
    temp_dir = tempfile.gettempdir()
    filename = f"{base_name}_{os.getpid()}{suffix}"
    return os.path.join(temp_dir, filename)


def validate_video_file(video_path: str) -> bool:
    """
    動画ファイルの妥当性を検証
    
    Args:
        video_path: 動画ファイルのパス
        
    Returns:
        有効な場合True
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"動画ファイルが見つかりません: {video_path}")
    
    # 拡張子チェック
    valid_extensions = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    ext = os.path.splitext(video_path)[1].lower()
    
    if ext not in valid_extensions:
        raise ValueError(f"サポートされていない動画形式: {ext}")
    
    return True


def ensure_output_dir(output_dir: str) -> None:
    """
    出力ディレクトリを確保
    
    Args:
        output_dir: 出力ディレクトリのパス
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

