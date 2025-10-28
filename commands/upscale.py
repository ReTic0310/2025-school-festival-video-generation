"""upscale コマンド実装 - SeedVR2のみ実行"""

import os
import sys
import traceback
from pathlib import Path

from video_pipeline import (
    SeedVR2Processor,
    get_vram_info,
)
from video_pipeline.utils import ensure_output_dir, recommend_batch_size
from video_pipeline.metadata import find_edited_videos, load_metadata, validate_metadata


def run_upscale(
    input_dir: str,
    output_dir: str,
    batch_size: int = None,
):
    """
    編集済み動画をSeedVR2でアップスケール
    
    Args:
        input_dir: 入力ディレクトリ（編集済み動画が格納されている）
        output_dir: 出力ディレクトリ
        batch_size: SeedVR2のバッチサイズ（Noneの場合は自動設定）
    """
    print("="*60)
    print("SeedVR2 アップスケール処理")
    print("="*60)
    
    # 編集済み動画を検索
    try:
        edited_videos = find_edited_videos(input_dir)
        
        if not edited_videos:
            print(f"❌ エラー: {input_dir} に編集済み動画（*_edited.mp4）が見つかりません")
            print("\n先にLucy Editで編集動画を生成してください:")
            print("  uv run python main.py generate-edits <入力動画> prompts.json <出力ディレクトリ>")
            return False
        
        print(f"✓ 検出された編集済み動画: {len(edited_videos)}個")
        for video in edited_videos[:5]:  # 最初の5個を表示
            print(f"  - {os.path.basename(video)}")
        if len(edited_videos) > 5:
            print(f"  ... 他 {len(edited_videos) - 5}個")
        
    except Exception as e:
        print(f"❌ 動画の検索エラー: {e}")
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
    
    if batch_size < 5:
        print(f"\n⚠️ 警告: batch_size={batch_size}では時間的整合性が無効化される可能性があります")
    
    # SeedVR2プロセッサの初期化
    print("\nSeedVR2プロセッサを初期化中...")
    seedvr2_processor = SeedVR2Processor()
    
    # 各動画を処理
    print(f"\n{'='*60}")
    print(f"アップスケール開始: {len(edited_videos)}個の動画")
    print(f"{'='*60}\n")
    
    success_count = 0
    failed_videos = []
    
    for i, video_path in enumerate(edited_videos, 1):
        video_name = Path(video_path).stem  # 拡張子なし
        
        # _edited を削除してベース名を取得
        if video_name.endswith("_edited"):
            base_name = video_name[:-7]  # "_edited" を削除
        else:
            base_name = video_name
        
        print(f"\n{'='*60}")
        print(f"処理 [{i}/{len(edited_videos)}]: {os.path.basename(video_path)}")
        print(f"{'='*60}")
        
        try:
            # メタデータを読み込み
            metadata = load_metadata(video_path)
            
            # メタデータの検証
            if not validate_metadata(metadata):
                raise ValueError("メタデータが不正です")
            
            original_width = metadata["original_width"]
            original_height = metadata["original_height"]
            
            print(f"元の解像度: {original_width}x{original_height}")
            
            # 出力ファイル名: {base_name}_upscaled.mp4
            output_filename = f"{base_name}_upscaled.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # SeedVR2でアップスケール
            upscaled_path = seedvr2_processor.upscale_video(
                input_video_path=video_path,
                output_path=output_path,
                target_width=original_width,
                target_height=original_height,
                batch_size=batch_size,
            )
            
            print(f"✓ 出力: {upscaled_path}")
            
            success_count += 1
            print(f"\n✓ [{i}/{len(edited_videos)}] 完了")
            
        except FileNotFoundError as e:
            print(f"\n❌ [{i}/{len(edited_videos)}] 失敗: メタデータが見つかりません")
            print(f"エラー: {e}")
            print(f"メタデータファイル（*_metadata.json）が必要です")
            
            failed_videos.append({
                "video": os.path.basename(video_path),
                "error": str(e),
            })
            
            print("\n次の動画に進みます...")
            continue
            
        except Exception as e:
            print(f"\n❌ [{i}/{len(edited_videos)}] 失敗")
            print(f"エラー: {e}")
            print(f"詳細:")
            traceback.print_exc()
            
            failed_videos.append({
                "video": os.path.basename(video_path),
                "error": str(e),
            })
            
            print("\n次の動画に進みます...")
            continue
    
    # クリーンアップ
    seedvr2_processor.unload_model()
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("アップスケール完了")
    print(f"{'='*60}")
    print(f"成功: {success_count}/{len(edited_videos)}")
    print(f"失敗: {len(failed_videos)}/{len(edited_videos)}")
    
    if failed_videos:
        print("\n失敗した動画:")
        for failed in failed_videos:
            print(f"  - {failed['video']}: {failed['error']}")
    
    print(f"\n出力ディレクトリ: {output_dir}")
    print(f"  生成されたアップスケール動画: {success_count}個")
    print(f"  形式: *_upscaled.mp4")
    print(f"{'='*60}\n")
    
    return success_count > 0


