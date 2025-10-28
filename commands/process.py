"""process コマンド実装"""

import os
import sys
import traceback
from pathlib import Path

from video_pipeline import (
    LucyEditProcessor,
    SeedVR2Processor,
    load_prompts,
    get_vram_info,
    create_temp_path,
)
from video_pipeline.utils import validate_video_file, ensure_output_dir, recommend_batch_size


def run_process(
    input_video: str,
    prompts_json: str,
    output_dir: str,
    batch_size: int = None,
    num_frames: int = 81,
    skip_lucy_edit: bool = False,
    skip_seedvr2: bool = False,
):
    """
    動画処理パイプラインを実行
    
    Args:
        input_video: 入力動画のパス
        prompts_json: プロンプトJSONファイルのパス
        output_dir: 出力ディレクトリ
        batch_size: SeedVR2のバッチサイズ（Noneの場合は自動設定）
        num_frames: Lucy Editのフレーム数
        skip_lucy_edit: Lucy Edit処理をスキップ
        skip_seedvr2: SeedVR2処理をスキップ
    """
    print("="*60)
    print("動画処理パイプライン開始")
    print("="*60)
    
    # 入力の検証
    try:
        validate_video_file(input_video)
        print(f"✓ 入力動画: {input_video}")
    except Exception as e:
        print(f"❌ 入力動画のエラー: {e}")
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
        print(f"✓ 出力ディレクトリ: {output_dir}")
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
    
    # 各プロンプトを処理
    print(f"\n{'='*60}")
    print(f"処理開始: {len(prompts)}件のプロンプト")
    print(f"{'='*60}\n")
    
    success_count = 0
    failed_prompts = []
    
    for i, prompt_data in enumerate(prompts, 1):
        prompt_id = prompt_data.get("id", f"prompt_{i}")
        prompt = prompt_data.get("prompt", "")
        negative_prompt = prompt_data.get("negative_prompt", "")
        
        print(f"\n{'='*60}")
        print(f"処理 [{i}/{len(prompts)}]: {prompt_id}")
        print(f"{'='*60}")
        print(f"プロンプト: {prompt}")
        if negative_prompt:
            print(f"ネガティブ: {negative_prompt}")
        
        temp_file = None
        original_width = None
        original_height = None
        
        try:
            # Step 1: Lucy Editで編集
            if not skip_lucy_edit:
                temp_file = create_temp_path(f"lucy_edit_{prompt_id}")
                
                # Lucy Editは元の解像度も返す
                temp_file, (original_width, original_height) = lucy_processor.edit_video(
                    input_video_path=input_video,
                    prompt=prompt,
                    output_path=temp_file,
                    negative_prompt=negative_prompt,
                    num_frames=num_frames,
                )
                
                # SeedVR2をスキップする場合は一時ファイルを最終出力にコピー
                if skip_seedvr2:
                    final_output = os.path.join(output_dir, f"{prompt_id}.mp4")
                    import shutil
                    shutil.copy2(temp_file, final_output)
                    print(f"✓ 出力: {final_output}")
                    
            else:
                # Lucy Editをスキップする場合は入力動画を使用し、解像度を取得
                import cv2
                temp_file = input_video
                cap = cv2.VideoCapture(input_video)
                original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
            
            # Step 2: SeedVR2でアップスケール（元の解像度に戻す）
            if not skip_seedvr2:
                final_output = os.path.join(output_dir, f"{prompt_id}_upscaled.mp4")
                
                seedvr2_processor.upscale_video(
                    input_video_path=temp_file,
                    output_path=final_output,
                    target_width=original_width,
                    target_height=original_height,
                    batch_size=batch_size,
                )
                
                print(f"✓ 出力: {final_output}")
            
            # Step 3: 一時ファイルの削除
            if temp_file and temp_file != input_video and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    print(f"一時ファイルを削除: {temp_file}")
                except Exception as e:
                    print(f"警告: 一時ファイルの削除に失敗: {e}")
            
            success_count += 1
            print(f"\n✓ [{i}/{len(prompts)}] 完了: {prompt_id}")
            
        except Exception as e:
            print(f"\n❌ [{i}/{len(prompts)}] 失敗: {prompt_id}")
            print(f"エラー: {e}")
            print(f"詳細:")
            traceback.print_exc()
            
            failed_prompts.append({
                "id": prompt_id,
                "error": str(e),
            })
            
            # 一時ファイルのクリーンアップ
            if temp_file and temp_file != input_video and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
            
            print("\n次のプロンプトに進みます...")
            continue
    
    # クリーンアップ
    if lucy_processor:
        lucy_processor.unload_pipeline()
    
    if seedvr2_processor:
        seedvr2_processor.unload_model()
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("処理完了")
    print(f"{'='*60}")
    print(f"成功: {success_count}/{len(prompts)}")
    print(f"失敗: {len(failed_prompts)}/{len(prompts)}")
    
    if failed_prompts:
        print("\n失敗したプロンプト:")
        for failed in failed_prompts:
            print(f"  - {failed['id']}: {failed['error']}")
    
    print(f"\n出力ディレクトリ: {output_dir}")
    print(f"{'='*60}\n")
    
    return success_count > 0

