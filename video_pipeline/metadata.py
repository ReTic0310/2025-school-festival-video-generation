"""動画メタデータの保存・読み込みモジュール"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional


def save_metadata(
    output_path: str,
    original_width: int,
    original_height: int,
    edited_width: int = 832,
    edited_height: int = 480,
    source_video: str = "",
    prompt_id: str = "",
    additional_data: Optional[Dict] = None,
):
    """
    編集済み動画のメタデータを保存
    
    Args:
        output_path: 編集済み動画のパス（.mp4）
        original_width: 元の動画の幅
        original_height: 元の動画の高さ
        edited_width: 編集後の幅（デフォルト: 832）
        edited_height: 編集後の高さ（デフォルト: 480）
        source_video: 元動画のパス
        prompt_id: プロンプトID
        additional_data: 追加データ（辞書）
    """
    # メタデータファイルのパスを生成（.mp4を.jsonに置換）
    metadata_path = output_path.replace(".mp4", "_metadata.json")
    
    metadata = {
        "original_width": original_width,
        "original_height": original_height,
        "edited_width": edited_width,
        "edited_height": edited_height,
        "source_video": source_video,
        "prompt_id": prompt_id,
        "edited_video": output_path,
        "timestamp": datetime.now().isoformat(),
    }
    
    # 追加データをマージ
    if additional_data:
        metadata.update(additional_data)
    
    # JSONファイルとして保存
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    print(f"メタデータ保存: {metadata_path}")


def load_metadata(video_path: str) -> Dict:
    """
    編集済み動画のメタデータを読み込み
    
    Args:
        video_path: 編集済み動画のパス（.mp4）または メタデータファイルのパス（.json）
        
    Returns:
        メタデータの辞書
        
    Raises:
        FileNotFoundError: メタデータファイルが見つからない場合
        json.JSONDecodeError: JSONの解析に失敗した場合
    """
    # .mp4の場合は.jsonに変換、既に.jsonの場合はそのまま
    if video_path.endswith(".mp4"):
        metadata_path = video_path.replace(".mp4", "_metadata.json")
    elif video_path.endswith("_metadata.json"):
        metadata_path = video_path
    else:
        # 拡張子が不明な場合は_metadata.jsonを追加
        metadata_path = video_path + "_metadata.json"
    
    if not os.path.exists(metadata_path):
        raise FileNotFoundError(f"メタデータファイルが見つかりません: {metadata_path}")
    
    with open(metadata_path, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    return metadata


def find_edited_videos(directory: str) -> list:
    """
    指定ディレクトリから編集済み動画（*_edited.mp4）を検索
    
    Args:
        directory: 検索するディレクトリ
        
    Returns:
        編集済み動画のパスリスト（ソート済み）
    """
    edited_videos = []
    dir_path = Path(directory)
    
    if not dir_path.exists():
        return []
    
    # *_edited.mp4 パターンでファイルを検索
    for video_file in dir_path.glob("*_edited.mp4"):
        if video_file.is_file():
            edited_videos.append(str(video_file))
    
    edited_videos.sort()
    return edited_videos


def find_edited_videos_recursive(root_directory: str) -> Dict[str, list]:
    """
    指定ディレクトリ配下を再帰的に検索し、クラスごとの編集済み動画を取得
    
    Args:
        root_directory: 検索するルートディレクトリ
        
    Returns:
        {クラス名: [編集済み動画のパスリスト]} の辞書
    """
    class_videos = {}
    root_path = Path(root_directory)
    
    if not root_path.exists():
        return {}
    
    # 各サブディレクトリ（クラス）を探索
    for class_dir in root_path.iterdir():
        if not class_dir.is_dir():
            continue
        
        class_name = class_dir.name
        videos = find_edited_videos(str(class_dir))
        
        if videos:
            class_videos[class_name] = videos
    
    return class_videos


def validate_metadata(metadata: Dict) -> bool:
    """
    メタデータの妥当性を検証
    
    Args:
        metadata: メタデータの辞書
        
    Returns:
        妥当ならTrue、不正ならFalse
    """
    required_keys = ["original_width", "original_height", "edited_width", "edited_height"]
    
    for key in required_keys:
        if key not in metadata:
            print(f"警告: メタデータに必須キー '{key}' がありません")
            return False
        
        if not isinstance(metadata[key], int) or metadata[key] <= 0:
            print(f"警告: メタデータのキー '{key}' の値が不正です: {metadata[key]}")
            return False
    
    return True


