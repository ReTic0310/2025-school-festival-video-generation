"""batch-generate-edits コマンド実装 - Lucy Editバッチ処理"""

import os
import sys
import traceback
from pathlib import Path
from typing import List, Dict

from video_pipeline import (
    LucyEditProcessor,
    load_prompts,
    get_vram_info,
)
from video_pipeline.utils import validate_video_file, ensure_output_dir
from video_pipeline.metadata import save_metadata


def find_videos_by_class(input_dir: str) -> Dict[str, List[str]]:
    """
    入力ディレクトリからクラスごとの動画ファイルを検索
    
    Args:
        input_dir: 入力ルートディレクトリ
        
    Returns:
        {クラス名: [動画パスのリスト]} の辞書
    """
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    class_videos = {}
    
    input_path = Path(input_dir)
    
    if not input_path.exists():
        raise FileNotFoundError(f"入力ディレクトリが見つかりません: {input_dir}")
    
    # クラスフォルダを探索
    for class_dir in input_path.iterdir():
        if not class_dir.is_dir():
            continue
        
        class_name = class_dir.name
        videos = []
        
        # クラスフォルダ内の動画を検索
        for video_file in class_dir.iterdir():
            if video_file.is_file() and video_file.suffix.lower() in video_extensions:
                videos.append(str(video_file))
        
        if videos:
            videos.sort()  # ファイル名でソート
            class_videos[class_name] = videos
    
    return class_videos


def run_batch_generate_edits(
    input_dir: str,
    prompts_json: str,
    output_dir: str,
    num_frames: int = None,
    max_videos: int = None,
    random_seed: int = 42,
):
    """
    クラスごとに分類された複数動画をLucy Editで一括編集
    
    Args:
        input_dir: 入力ルートディレクトリ（クラスフォルダを含む）
        prompts_json: プロンプトJSONファイルのパス
        output_dir: 出力ルートディレクトリ
        num_frames: Lucy Editのフレーム数
        max_videos: 最大生成動画数（Noneの場合は全組み合わせ生成）
        random_seed: ランダムサンプリングのシード値
    """
    print("="*60)
    print("Lucy Edit バッチ編集動画生成（クラス別）")
    print("="*60)
    
    # クラスごとの動画を検索
    try:
        class_videos = find_videos_by_class(input_dir)
        
        if not class_videos:
            print(f"❌ エラー: {input_dir} に動画ファイルが見つかりません")
            print("フォルダ構造を確認してください:")
            print("  inputs/")
            print("    class1/")
            print("      video1.mp4")
            print("      video2.mp4")
            print("    class2/")
            print("      video1.mp4")
            return False
        
        total_videos = sum(len(videos) for videos in class_videos.values())
        print(f"✓ 検出されたクラス: {len(class_videos)}個")
        print(f"✓ 合計動画数: {total_videos}個")
        
        for class_name, videos in class_videos.items():
            print(f"  - {class_name}: {len(videos)}個")
        
    except Exception as e:
        print(f"❌ 動画の検索エラー: {e}")
        return False
    
    # プロンプトの読み込み
    try:
        prompts = load_prompts(prompts_json)
        print(f"✓ プロンプト読込: {len(prompts)}件")
    except Exception as e:
        print(f"❌ プロンプト読込エラー: {e}")
        return False
    
    # 出力ディレクトリの確保
    try:
        ensure_output_dir(output_dir)
        print(f"✓ 出力ルートディレクトリ: {output_dir}")
    except Exception as e:
        print(f"❌ 出力ディレクトリのエラー: {e}")
        return False
    
    # VRAM情報
    vram_info = get_vram_info()
    if vram_info["total"] > 0:
        print(f"\nVRAM情報:")
        print(f"  総容量: {vram_info['total']:.1f} GB")
        print(f"  使用可能: {vram_info['free']:.1f} GB")
    else:
        print("\n警告: CUDA GPUが検出されませんでした")
    
    # Lucy Editプロセッサの初期化
    print("\nLucy Editプロセッサを初期化中...")
    lucy_processor = LucyEditProcessor()
    
    # 全タスクのリストを作成（クラス、動画、プロンプトの組み合わせ）
    all_tasks = []
    for class_name, videos in class_videos.items():
        for video_path in videos:
            for prompt_data in prompts:
                all_tasks.append({
                    "class_name": class_name,
                    "video_path": video_path,
                    "prompt_data": prompt_data,
                })
    
    total_possible_tasks = len(all_tasks)
    
    # 最大生成数の制限
    if max_videos is not None and max_videos < total_possible_tasks:
        import random
        random.seed(random_seed)
        all_tasks = random.sample(all_tasks, max_videos)
        print(f"\n⚠️ 最大生成数制限: {max_videos}個（全組み合わせ: {total_possible_tasks}個）")
        print(f"   ランダムに{max_videos}個を選択します（シード値: {random_seed}）")
    
    total_tasks = len(all_tasks)
    
    # 統計情報
    print(f"\n{'='*60}")
    print(f"編集開始")
    print(f"  クラス数: {len(class_videos)}")
    print(f"  動画数: {total_videos}")
    print(f"  プロンプト数: {len(prompts)}")
    if max_videos is not None:
        print(f"  最大生成数: {max_videos}")
        print(f"  全組み合わせ: {total_possible_tasks}")
    print(f"  実行タスク数: {total_tasks}")
    print(f"{'='*60}\n")
    
    success_count = 0
    failed_tasks = []
    
    # タスクごとに処理
    for task_index, task in enumerate(all_tasks, 1):
        class_name = task["class_name"]
        video_path = task["video_path"]
        prompt_data = task["prompt_data"]
        
        video_name = Path(video_path).stem
        prompt_id = prompt_data.get("id", "unknown")
        prompt = prompt_data.get("prompt", "")
        negative_prompt = prompt_data.get("negative_prompt", "")
        
        # クラスごとの出力ディレクトリを確保
        class_output_dir = os.path.join(output_dir, class_name)
        ensure_output_dir(class_output_dir)
        
        print(f"\n{'='*60}")
        print(f"タスク [{task_index}/{total_tasks}]")
        print(f"  クラス: {class_name}")
        print(f"  動画: {os.path.basename(video_path)}")
        print(f"  プロンプト: {prompt_id}")
        print(f"{'='*60}")
        print(f"編集内容: {prompt[:80]}...")
        
        try:
            # 出力ファイル名を生成
            # 例: hold_0000_costume_change_traditional_edited.mp4
            output_filename = f"{video_name}_{prompt_id}_edited.mp4"
            output_path = os.path.join(class_output_dir, output_filename)
            
            # Lucy Editで編集
            edited_path, (original_width, original_height) = lucy_processor.edit_video(
                input_video_path=video_path,
                prompt=prompt,
                output_path=output_path,
                negative_prompt=negative_prompt,
                num_frames=num_frames,
            )
            
            # メタデータを保存
            save_metadata(
                output_path=edited_path,
                original_width=original_width,
                original_height=original_height,
                edited_width=832,
                edited_height=480,
                source_video=video_path,
                prompt_id=prompt_id,
                additional_data={
                    "class_name": class_name,
                    "prompt": prompt,
                    "negative_prompt": negative_prompt,
                    "num_frames": num_frames,
                }
            )
            
            print(f"✓ 出力: {edited_path}")
            print(f"✓ 元の解像度: {original_width}x{original_height}")
            
            success_count += 1
            print(f"\n✓ [{task_index}/{total_tasks}] 完了")
            
        except Exception as e:
            print(f"\n❌ [{task_index}/{total_tasks}] 失敗")
            print(f"エラー: {e}")
            
            failed_tasks.append({
                "class": class_name,
                "video": os.path.basename(video_path),
                "prompt_id": prompt_id,
                "error": str(e),
            })
            
            print("\n次のタスクに進みます...")
            continue
    
    # クリーンアップ
    lucy_processor.unload_pipeline()
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("バッチ編集完了")
    print(f"{'='*60}")
    print(f"成功: {success_count}/{total_tasks}")
    print(f"失敗: {len(failed_tasks)}/{total_tasks}")
    
    if failed_tasks:
        print("\n失敗したタスク:")
        for failed in failed_tasks:
            print(f"  - {failed['class']}/{failed['video']} × {failed['prompt_id']}: {failed['error']}")
    
    # クラスごとの結果
    print(f"\n出力ディレクトリ構造:")
    for class_name in class_videos.keys():
        class_output_dir = os.path.join(output_dir, class_name)
        if os.path.exists(class_output_dir):
            files = [f for f in os.listdir(class_output_dir) if f.endswith('_edited.mp4')]
            print(f"  {class_name}/: {len(files)}個の編集済み動画")
    
    print(f"\n{'='*60}\n")
    
    return success_count > 0


