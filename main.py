"""
Lucy Edit + SeedVR2 動画処理パイプライン

使用方法:
  python main.py setup
    環境構築を実行

  python main.py process <入力動画> <プロンプトJSON> <出力ディレクトリ> [オプション]
    動画処理を実行

オプション:
  --batch-size N        SeedVR2のバッチサイズ（デフォルト: 自動設定）
  --num-frames N        Lucy Editのフレーム数（デフォルト: 81）
  --skip-lucy-edit      Lucy Edit処理をスキップ
  --skip-seedvr2        SeedVR2処理をスキップ
"""

import sys
import argparse
from commands import (
    run_setup,
    run_process,
    run_batch_process,
    run_generate_edits,
    run_batch_generate_edits,
    run_upscale,
    run_batch_upscale,
)


def main():
    parser = argparse.ArgumentParser(
        description="Lucy Edit + SeedVR2 動画処理パイプライン",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="コマンド")
    
    # setupコマンド
    setup_parser = subparsers.add_parser(
        "setup",
        help="環境構築を実行",
    )
    
    # processコマンド
    process_parser = subparsers.add_parser(
        "process",
        help="動画処理を実行",
    )
    process_parser.add_argument(
        "input_video",
        help="入力動画のパス",
    )
    process_parser.add_argument(
        "prompts_json",
        help="プロンプトJSONファイルのパス",
    )
    process_parser.add_argument(
        "output_dir",
        help="出力ディレクトリ",
    )
    process_parser.add_argument(
        "--batch-size",
        type=int,
        default=None,
        help="SeedVR2のバッチサイズ（デフォルト: 自動設定）",
    )
    process_parser.add_argument(
        "--num-frames",
        type=int,
        default=81,
        help="Lucy Editのフレーム数（デフォルト: 81）",
    )
    process_parser.add_argument(
        "--skip-lucy-edit",
        action="store_true",
        help="Lucy Edit処理をスキップ",
    )
    process_parser.add_argument(
        "--skip-seedvr2",
        action="store_true",
        help="SeedVR2処理をスキップ",
    )
    
    # batch-processコマンド（クラス別の複数動画処理）
    batch_parser = subparsers.add_parser(
        "batch-process",
        help="クラスごとに分類された複数動画を一括処理",
    )
    batch_parser.add_argument(
        "input_dir",
        help="入力ルートディレクトリ（クラスフォルダを含む）",
    )
    batch_parser.add_argument(
        "prompts_json",
        help="プロンプトJSONファイルのパス",
    )
    batch_parser.add_argument(
        "output_dir",
        help="出力ルートディレクトリ",
    )
    batch_parser.add_argument(
        "--batch-size",
        type=int,
        default=None,
        help="SeedVR2のバッチサイズ（デフォルト: 自動設定）",
    )
    batch_parser.add_argument(
        "--num-frames",
        type=int,
        default=81,
        help="Lucy Editのフレーム数（デフォルト: 81）",
    )
    batch_parser.add_argument(
        "--skip-lucy-edit",
        action="store_true",
        help="Lucy Edit処理をスキップ",
    )
    batch_parser.add_argument(
        "--skip-seedvr2",
        action="store_true",
        help="SeedVR2処理をスキップ",
    )
    batch_parser.add_argument(
        "--max-videos",
        type=int,
        default=None,
        help="最大生成動画数（デフォルト: 全組み合わせ生成）",
    )
    batch_parser.add_argument(
        "--random-seed",
        type=int,
        default=42,
        help="ランダムサンプリングのシード値（デフォルト: 42）",
    )
    
    # generate-editsコマンド（Lucy Editのみ実行）
    generate_edits_parser = subparsers.add_parser(
        "generate-edits",
        help="Lucy Editのみ実行して編集済み動画を生成",
    )
    generate_edits_parser.add_argument(
        "input_video",
        help="入力動画のパス",
    )
    generate_edits_parser.add_argument(
        "prompts_json",
        help="プロンプトJSONファイルのパス",
    )
    generate_edits_parser.add_argument(
        "output_dir",
        help="出力ディレクトリ",
    )
    generate_edits_parser.add_argument(
        "--num-frames",
        type=int,
        default=None,
        help="Lucy Editのフレーム数（デフォルト: 入力動画と同じ）",
    )
    
    # batch-generate-editsコマンド（Lucy Editバッチ処理）
    batch_generate_edits_parser = subparsers.add_parser(
        "batch-generate-edits",
        help="クラスごとに分類された複数動画をLucy Editで一括編集",
    )
    batch_generate_edits_parser.add_argument(
        "input_dir",
        help="入力ルートディレクトリ（クラスフォルダを含む）",
    )
    batch_generate_edits_parser.add_argument(
        "prompts_json",
        help="プロンプトJSONファイルのパス",
    )
    batch_generate_edits_parser.add_argument(
        "output_dir",
        help="出力ルートディレクトリ",
    )
    batch_generate_edits_parser.add_argument(
        "--num-frames",
        type=int,
        default=None,
        help="Lucy Editのフレーム数（デフォルト: 入力動画と同じ）",
    )
    batch_generate_edits_parser.add_argument(
        "--max-videos",
        type=int,
        default=None,
        help="最大生成動画数（デフォルト: 全組み合わせ生成）",
    )
    batch_generate_edits_parser.add_argument(
        "--random-seed",
        type=int,
        default=42,
        help="ランダムサンプリングのシード値（デフォルト: 42）",
    )
    
    # upscaleコマンド（SeedVR2のみ実行）
    upscale_parser = subparsers.add_parser(
        "upscale",
        help="編集済み動画をSeedVR2でアップスケール",
    )
    upscale_parser.add_argument(
        "input_dir",
        help="入力ディレクトリ（編集済み動画が格納されている）",
    )
    upscale_parser.add_argument(
        "output_dir",
        help="出力ディレクトリ",
    )
    upscale_parser.add_argument(
        "--batch-size",
        type=int,
        default=None,
        help="SeedVR2のバッチサイズ（デフォルト: 自動設定）",
    )
    
    # batch-upscaleコマンド（SeedVR2バッチ処理）
    batch_upscale_parser = subparsers.add_parser(
        "batch-upscale",
        help="クラスごとに分類された編集済み動画をSeedVR2で一括アップスケール",
    )
    batch_upscale_parser.add_argument(
        "input_dir",
        help="入力ルートディレクトリ（クラスフォルダを含む）",
    )
    batch_upscale_parser.add_argument(
        "output_dir",
        help="出力ルートディレクトリ",
    )
    batch_upscale_parser.add_argument(
        "--batch-size",
        type=int,
        default=None,
        help="SeedVR2のバッチサイズ（デフォルト: 自動設定）",
    )
    
    # 引数がない場合はヘルプを表示
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    
    args = parser.parse_args()
    
    # コマンド実行
    if args.command == "setup":
        success = run_setup()
        sys.exit(0 if success else 1)
        
    elif args.command == "process":
        success = run_process(
            input_video=args.input_video,
            prompts_json=args.prompts_json,
            output_dir=args.output_dir,
            batch_size=args.batch_size,
            num_frames=args.num_frames,
            skip_lucy_edit=args.skip_lucy_edit,
            skip_seedvr2=args.skip_seedvr2,
        )
        sys.exit(0 if success else 1)
        
    elif args.command == "batch-process":
        success = run_batch_process(
            input_dir=args.input_dir,
            prompts_json=args.prompts_json,
            output_dir=args.output_dir,
            batch_size=args.batch_size,
            num_frames=args.num_frames,
            skip_lucy_edit=args.skip_lucy_edit,
            skip_seedvr2=args.skip_seedvr2,
            max_videos=args.max_videos,
            random_seed=args.random_seed,
        )
        sys.exit(0 if success else 1)
        
    elif args.command == "generate-edits":
        success = run_generate_edits(
            input_video=args.input_video,
            prompts_json=args.prompts_json,
            output_dir=args.output_dir,
            num_frames=args.num_frames,
        )
        sys.exit(0 if success else 1)
        
    elif args.command == "batch-generate-edits":
        success = run_batch_generate_edits(
            input_dir=args.input_dir,
            prompts_json=args.prompts_json,
            output_dir=args.output_dir,
            num_frames=args.num_frames,
            max_videos=args.max_videos,
            random_seed=args.random_seed,
        )
        sys.exit(0 if success else 1)
        
    elif args.command == "upscale":
        success = run_upscale(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            batch_size=args.batch_size,
        )
        sys.exit(0 if success else 1)
        
    elif args.command == "batch-upscale":
        success = run_batch_upscale(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            batch_size=args.batch_size,
        )
        sys.exit(0 if success else 1)
        
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
