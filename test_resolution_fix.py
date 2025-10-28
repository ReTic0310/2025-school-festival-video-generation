#!/usr/bin/env python3
"""
解像度保持機能のテストスクリプト
"""

import cv2
import sys
from pathlib import Path

def test_resolution_preservation(input_video: str):
    """
    入力動画の解像度を検出してレポート
    
    Args:
        input_video: 入力動画のパス
    """
    print("="*60)
    print("解像度保持機能のテスト")
    print("="*60)
    
    # 入力動画の解像度を取得
    if not Path(input_video).exists():
        print(f"❌ エラー: {input_video} が見つかりません")
        return False
    
    cap = cv2.VideoCapture(input_video)
    
    if not cap.isOpened():
        print(f"❌ エラー: {input_video} を開けません")
        return False
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    cap.release()
    
    print(f"\n✅ 入力動画情報:")
    print(f"  パス: {input_video}")
    print(f"  解像度: {width}x{height}")
    print(f"  FPS: {fps:.2f}")
    print(f"  フレーム数: {frame_count}")
    print(f"  アスペクト比: {width/height:.3f}")
    
    # アスペクト比の判定
    aspect_ratio = width / height
    if 0.55 < aspect_ratio < 0.58:  # 1080/1920 = 0.5625
        orientation = "縦動画（スマホ）"
    elif 1.7 < aspect_ratio < 1.8:  # 16:9
        orientation = "横動画（16:9）"
    elif 1.3 < aspect_ratio < 1.4:  # 4:3
        orientation = "横動画（4:3）"
    else:
        orientation = f"カスタム比率（{width}:{height}）"
    
    print(f"  動画タイプ: {orientation}")
    
    print(f"\n📌 処理後の期待される出力:")
    print(f"  解像度: {width}x{height} (同じ)")
    print(f"  アスペクト比: {aspect_ratio:.3f} (同じ)")
    
    print(f"\n🔧 処理フロー:")
    print(f"  1. Lucy Edit: {width}x{height} → 832x480 (一時的)")
    print(f"  2. SeedVR2: 832x480 → {width}x{height} (復元)")
    
    print(f"\n✨ 修正により、出力は必ず {width}x{height} になります！")
    print("="*60)
    
    return True


def check_output_video(output_video: str, expected_width: int, expected_height: int):
    """
    出力動画の解像度を確認
    
    Args:
        output_video: 出力動画のパス
        expected_width: 期待される幅
        expected_height: 期待される高さ
    """
    print("\n" + "="*60)
    print("出力動画の検証")
    print("="*60)
    
    if not Path(output_video).exists():
        print(f"❌ エラー: {output_video} が見つかりません")
        print("まだ処理が完了していない可能性があります")
        return False
    
    cap = cv2.VideoCapture(output_video)
    
    if not cap.isOpened():
        print(f"❌ エラー: {output_video} を開けません")
        return False
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    cap.release()
    
    print(f"\n出力動画情報:")
    print(f"  パス: {output_video}")
    print(f"  実際の解像度: {width}x{height}")
    print(f"  期待される解像度: {expected_width}x{expected_height}")
    
    if width == expected_width and height == expected_height:
        print(f"\n✅ 成功！解像度が正しく保持されています！")
        return True
    else:
        print(f"\n❌ 失敗: 解像度が一致しません")
        print(f"   期待: {expected_width}x{expected_height}")
        print(f"   実際: {width}x{height}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  1. 入力動画の情報を表示:")
        print("     python test_resolution_fix.py <input_video>")
        print()
        print("  2. 出力動画を検証:")
        print("     python test_resolution_fix.py <input_video> <output_video>")
        print()
        print("例:")
        print("  python test_resolution_fix.py inputs/advance/advance_0003.mp4")
        print("  python test_resolution_fix.py inputs/advance/advance_0003.mp4 outputs/advance/advance_0003_costume_change_upscaled.mp4")
        sys.exit(1)
    
    input_video = sys.argv[1]
    
    # 入力動画の情報を表示
    if not test_resolution_preservation(input_video):
        sys.exit(1)
    
    # 出力動画が指定された場合は検証
    if len(sys.argv) >= 3:
        output_video = sys.argv[2]
        
        # 期待される解像度を取得
        cap = cv2.VideoCapture(input_video)
        expected_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        expected_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        
        if not check_output_video(output_video, expected_width, expected_height):
            sys.exit(1)
    else:
        print("\n💡 ヒント: 処理後に出力動画を検証するには:")
        print(f"   python test_resolution_fix.py {input_video} <output_video_path>")

