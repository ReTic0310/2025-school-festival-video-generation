"""SeedVR2アップスケールモジュール"""

import os
import sys
import torch
from pathlib import Path
from typing import Optional


class SeedVR2Processor:
    """SeedVR2を使った動画アップスケールプロセッサ"""
    
    def __init__(
        self,
        comfyui_repo_path: str = "./ComfyUI-SeedVR2_VideoUpscaler",
        model_variant: str = "3B_FP8",
        device: Optional[str] = None,
    ):
        """
        初期化
        
        Args:
            comfyui_repo_path: ComfyUI SeedVR2リポジトリのパス
            model_variant: モデルバリアント（"3B_FP8", "3B_FP16", "7B_FP8", "7B_FP16"）
            device: 実行デバイス（Noneの場合は自動選択）
        """
        self.comfyui_repo_path = os.path.abspath(comfyui_repo_path)
        self.model_variant = model_variant
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        
        print(f"SeedVR2: デバイス {self.device} を使用")
        print(f"SeedVR2: モデルバリアント {self.model_variant}")
    
    def load_model(self):
        """モデルをロード"""
        if self.model is not None:
            print("SeedVR2: モデルは既にロード済みです")
            return
        
        # ComfyUIリポジトリの存在確認
        if not os.path.exists(self.comfyui_repo_path):
            raise FileNotFoundError(
                f"SeedVR2リポジトリが見つかりません: {self.comfyui_repo_path}\n"
                f"setup環境構築を先に実行してください。"
            )
        
        # リポジトリをパスに追加
        if self.comfyui_repo_path not in sys.path:
            sys.path.insert(0, self.comfyui_repo_path)
        
        try:
            print(f"SeedVR2: モデルをロード中... ({self.model_variant})")
            
            # SeedVR2モデルのロード
            # 注意: 実際のComfyUI-SeedVR2の実装に合わせて調整が必要
            from seedvr2_loader import SeedVR2Model
            
            self.model = SeedVR2Model(
                variant=self.model_variant,
                device=self.device,
            )
            
            print("SeedVR2: モデルのロードが完了しました")
            
        except ImportError as e:
            # フォールバック: 基本的な実装を提供
            print(f"警告: SeedVR2モジュールのインポートに失敗: {e}")
            print("フォールバック実装を使用します")
            self._setup_fallback_model()
            
        except Exception as e:
            raise RuntimeError(f"SeedVR2モデルのロードに失敗: {e}")
    
    def _setup_fallback_model(self):
        """フォールバック用のモデル設定"""
        # 実際のSeedVR2が使えない場合の基本的なアップスケーラー
        print("注意: これはフォールバック実装です。実際のSeedVR2を使用するには、")
        print("ComfyUI-SeedVR2_VideoUpscalerリポジトリを正しくセットアップしてください。")
        self.model = "fallback"
    
    def upscale_video(
        self,
        input_video_path: str,
        output_path: str,
        target_width: int = None,
        target_height: int = None,
        batch_size: int = 5,
        preserve_vram: bool = True,
    ) -> str:
        """
        動画をアップスケール
        
        Args:
            input_video_path: 入力動画のパス（832x480想定）
            output_path: 出力パス
            target_width: ターゲット幅（Noneの場合は自動計算）
            target_height: ターゲット高さ（Noneの場合は自動計算）
            batch_size: バッチサイズ（推奨: 5以上）
            preserve_vram: VRAMを節約するか
            
        Returns:
            出力ファイルのパス
            
        Note:
            - batch_size 5未満では時間的整合性が無効化されます
            - target_width/heightを指定すると、元の解像度に正確に戻せます
        """
        if self.model is None:
            self.load_model()
        
        if not os.path.exists(input_video_path):
            raise FileNotFoundError(f"入力動画が見つかりません: {input_video_path}")
        
        if batch_size < 5:
            print(f"警告: batch_size={batch_size}は推奨値（5以上）を下回っています")
            print("時間的整合性が無効化される可能性があります")
        
        print(f"\n=== SeedVR2アップスケール開始 ===")
        print(f"入力: {input_video_path}")
        print(f"出力: {output_path}")
        if target_width and target_height:
            print(f"ターゲット解像度: {target_width}x{target_height}")
        else:
            print(f"ターゲット解像度: 自動計算")
        print(f"バッチサイズ: {batch_size}")
        
        try:
            # アップスケール実行
            if self.model == "fallback":
                self._fallback_upscale(input_video_path, output_path, target_width, target_height)
            else:
                self._seedvr2_upscale(
                    input_video_path,
                    output_path,
                    target_width,
                    target_height,
                    batch_size,
                    preserve_vram,
                )
            
            print(f"SeedVR2: アップスケール完了 → {output_path}")
            print(f"=== SeedVR2処理完了 ===\n")
            
            return output_path
            
        except torch.cuda.OutOfMemoryError:
            raise RuntimeError(
                f"VRAM不足エラー: batch_sizeを減らしてください（現在: {batch_size}）\n"
                f"推奨: batch_size=3 または 1 で再試行"
            )
        except Exception as e:
            raise RuntimeError(f"SeedVR2処理中にエラーが発生: {e}")
    
    def _seedvr2_upscale(
        self,
        input_path: str,
        output_path: str,
        target_width: int,
        target_height: int,
        batch_size: int,
        preserve_vram: bool,
    ):
        """
        実際のSeedVR2でアップスケール
        
        Args:
            input_path: 入力パス
            output_path: 出力パス
            target_width: ターゲット幅
            target_height: ターゲット高さ
            batch_size: バッチサイズ
            preserve_vram: VRAM節約
        """
        # 実際のSeedVR2 APIに合わせて実装
        result = self.model.upscale(
            video_path=input_path,
            target_width=target_width,
            target_height=target_height,
            batch_size=batch_size,
            preserve_vram=preserve_vram,
        )
        
        # 結果を保存
        output_dir = os.path.dirname(output_path)
        if output_dir:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        self.model.save(result, output_path)
    
    def _fallback_upscale(
        self,
        input_path: str,
        output_path: str,
        target_width: int = None,
        target_height: int = None,
    ):
        """
        フォールバック用の基本的なアップスケール
        
        Args:
            input_path: 入力パス
            output_path: 出力パス
            target_width: ターゲット幅
            target_height: ターゲット高さ
        """
        import cv2
        import numpy as np
        
        print("フォールバックアップスケーラーを使用（基本的なリサイズのみ）")
        
        # 動画を読み込み
        cap = cv2.VideoCapture(input_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # 最初のフレームで入力サイズを取得
        ret, first_frame = cap.read()
        if not ret:
            raise RuntimeError("動画の読み込みに失敗しました")
        
        input_height, input_width = first_frame.shape[:2]
        
        # 出力サイズを決定
        if target_width and target_height:
            # 明示的に指定された場合はそれを使用
            output_width = target_width
            output_height = target_height
        else:
            # 指定がない場合は、アスペクト比を維持して自動計算
            # 入力が832x480の場合、元の比率で拡大
            scale_factor = 2.5  # 832*2.5≈2080
            output_width = int(input_width * scale_factor)
            output_height = int(input_height * scale_factor)
        
        print(f"リサイズ: {input_width}x{input_height} → {output_width}x{output_height}")
        
        # 出力動画ライター
        output_dir = os.path.dirname(output_path)
        if output_dir:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (output_width, output_height))
        
        # フレームごとにリサイズ
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # バイキュービック補間でアップスケール
            resized = cv2.resize(
                frame,
                (output_width, output_height),
                interpolation=cv2.INTER_CUBIC,
            )
            
            out.write(resized)
            frame_count += 1
            
            if frame_count % 10 == 0:
                print(f"処理中... {frame_count}フレーム")
        
        cap.release()
        out.release()
        
        print(f"合計 {frame_count}フレームを処理しました")
    
    def unload_model(self):
        """モデルをアンロードしてメモリを解放"""
        if self.model is not None:
            if self.model != "fallback":
                del self.model
            self.model = None
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            print("SeedVR2: モデルをアンロードしました")

