"""generate-edits コマンド実装 - Lucy Editのみ実行"""

import os
import sys
import traceback
from pathlib import Path

from video_pipeline import (
    LucyEditProcessor,
    load_prompts,
    get_vram_info,
)
from video_pipeline.utils import validate_video_file, ensure_output_dir
from video_pipeline.metadata import save_metadata


def run_generate_edits(
    input_video: str,
    prompts_json: str,
    output_dir: str,
    num_frames: int = None,
):
    """
    Lucy Editのみを実行して編集済み動画を生成
    
    Args:
        input_video: 入力動画のパス
        prompts_json: プロンプトJSONファイルのパス
        output_dir: 出力ディレクトリ
        num_frames: Lucy Editのフレーム数
    """
    print("="*60)
    print("Lucy Edit 編集動画生成")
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
    
    # 各プロンプトを処理
    print(f"\n{'='*60}")
    print(f"編集開始: {len(prompts)}件のプロンプト")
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
        
        try:
            # 出力ファイル名: {video_name}_{prompt_id}_edited.mp4
            video_name = Path(input_video).stem
            output_filename = f"{video_name}_{prompt_id}_edited.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # Lucy Editで編集
            edited_path, (original_width, original_height) = lucy_processor.edit_video(
                input_video_path=input_video,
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
                source_video=input_video,
                prompt_id=prompt_id,
                additional_data={
                    "prompt": prompt,
                    "negative_prompt": negative_prompt,
                    "num_frames": num_frames,
                }
            )
            
            print(f"✓ 出力: {edited_path}")
            print(f"✓ 元の解像度: {original_width}x{original_height}")
            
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
            
            print("\n次のプロンプトに進みます...")
            continue
    
    # クリーンアップ
    lucy_processor.unload_pipeline()
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("編集完了")
    print(f"{'='*60}")
    print(f"成功: {success_count}/{len(prompts)}")
    print(f"失敗: {len(failed_prompts)}/{len(prompts)}")
    
    if failed_prompts:
        print("\n失敗したプロンプト:")
        for failed in failed_prompts:
            print(f"  - {failed['id']}: {failed['error']}")
    
    print(f"\n出力ディレクトリ: {output_dir}")
    print(f"  生成された編集済み動画: {success_count}個")
    print(f"  形式: *_edited.mp4 (832x480)")
    print(f"  メタデータ: *_metadata.json")
    print(f"{'='*60}\n")
    
    return success_count > 0


