"""batch_process コマンド実装 - クラスごとの複数動画処理"""

import os
import sys
import traceback
from pathlib import Path
from typing import List, Dict

from video_pipeline import (
    LucyEditProcessor,
    SeedVR2Processor,
    load_prompts,
    get_vram_info,
    create_temp_path,
)
from video_pipeline.utils import validate_video_file, ensure_output_dir, recommend_batch_size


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


def run_batch_process(
    input_dir: str,
    prompts_json: str,
    output_dir: str,
    batch_size: int = None,
    num_frames: int = 81,
    skip_lucy_edit: bool = False,
    skip_seedvr2: bool = False,
    max_videos: int = None,
    random_seed: int = 42,
):
    """
    クラスごとに分類された複数動画を一括処理
    
    Args:
        input_dir: 入力ルートディレクトリ（クラスフォルダを含む）
        prompts_json: プロンプトJSONファイルのパス
        output_dir: 出力ルートディレクトリ
        batch_size: SeedVR2のバッチサイズ（Noneの場合は自動設定）
        num_frames: Lucy Editのフレーム数
        skip_lucy_edit: Lucy Edit処理をスキップ
        skip_seedvr2: SeedVR2処理をスキップ
        max_videos: 最大生成動画数（Noneの場合は全組み合わせ生成）
        random_seed: ランダムサンプリングのシード値
    """
    print("="*60)
    print("バッチ動画処理パイプライン開始（クラス別）")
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
    
    # VRAM情報とバッチサイズの決定
    vram_info = get_vram_info()
    if vram_info["total"] > 0:
        print(f"\nVRAM情報:")
        print(f"  総容量: {vram_info['total']:.1f} GB")
        print(f"  使用可能: {vram_info['free']:.1f} GB")
        
        if batch_size is None:
            batch_size = recommend_batch_size(vram_info["total"])
            print(f"  推奨batch_size: {batch_size}")
    else:
        print("\n警告: CUDA GPUが検出されませんでした")
        if batch_size is None:
            batch_size = 1
    
    # プロセッサの初期化
    lucy_processor = None
    seedvr2_processor = None
    
    if not skip_lucy_edit:
        print("\nLucy Editプロセッサを初期化中...")
        lucy_processor = LucyEditProcessor()
    
    if not skip_seedvr2:
        print("\nSeedVR2プロセッサを初期化中...")
        seedvr2_processor = SeedVR2Processor()
    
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
    print(f"処理開始")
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
    
    # タスクごとに処理（選択されたタスクのみ）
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
        
        temp_file = None
        original_width = None
        original_height = None
        
        try:
            # 出力ファイル名を生成
            # 例: hold_0000_costume_change_traditional_upscaled.mp4
            output_filename = f"{video_name}_{prompt_id}"
            if not skip_seedvr2:
                output_filename += "_upscaled"
            output_filename += ".mp4"
            
            final_output = os.path.join(class_output_dir, output_filename)
            
            # 既に存在する場合はスキップ（オプション）
            # if os.path.exists(final_output):
            #     print(f"⏭ スキップ（既に存在）: {final_output}")
            #     success_count += 1
            #     continue
            
            # Step 1: Lucy Editで編集
            if not skip_lucy_edit:
                temp_file = create_temp_path(f"lucy_edit_{class_name}_{video_name}_{prompt_id}")
                
                # Lucy Editは元の解像度も返す
                temp_file, (original_width, original_height) = lucy_processor.edit_video(
                    input_video_path=video_path,
                    prompt=prompt,
                    output_path=temp_file,
                    negative_prompt=negative_prompt,
                    num_frames=num_frames,
                )
                
                # SeedVR2をスキップする場合は一時ファイルを最終出力にコピー
                if skip_seedvr2:
                    import shutil
                    shutil.copy2(temp_file, final_output)
                    print(f"✓ 出力: {final_output}")
                    
            else:
                # Lucy Editをスキップする場合は入力動画を使用し、解像度を取得
                import cv2
                temp_file = video_path
                cap = cv2.VideoCapture(video_path)
                original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
            
            # Step 2: SeedVR2でアップスケール（元の解像度に戻す）
            if not skip_seedvr2:
                seedvr2_processor.upscale_video(
                    input_video_path=temp_file,
                    output_path=final_output,
                    target_width=original_width,
                    target_height=original_height,
                    batch_size=batch_size,
                )
                
                print(f"✓ 出力: {final_output}")
            
            # Step 3: 一時ファイルの削除
            if temp_file and temp_file != video_path and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    print(f"一時ファイルを削除: {os.path.basename(temp_file)}")
                except Exception as e:
                    print(f"警告: 一時ファイルの削除に失敗: {e}")
            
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
            
            # 一時ファイルのクリーンアップ
            if temp_file and temp_file != video_path and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
            
            print("\n次のタスクに進みます...")
            continue
    
    # クリーンアップ
    if lucy_processor:
        lucy_processor.unload_pipeline()
    
    if seedvr2_processor:
        seedvr2_processor.unload_model()
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("バッチ処理完了")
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
            files = [f for f in os.listdir(class_output_dir) if f.endswith('.mp4')]
            print(f"  {class_name}/: {len(files)}個の動画")
    
    print(f"\n{'='*60}\n")
    
    return success_count > 0

