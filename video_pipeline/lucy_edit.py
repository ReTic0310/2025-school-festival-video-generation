"""Lucy Edit処理モジュール"""

import os
from typing import Optional
import torch
from pathlib import Path


class LucyEditProcessor:
    """Lucy Edit Dev (5B)を使った動画編集プロセッサ"""
    
    def __init__(
        self,
        model_id: str = "decart-ai/Lucy-Edit-Dev",
        device: Optional[str] = None,
    ):
        """
        初期化
        
        Args:
            model_id: Hugging FaceモデルID
            device: 実行デバイス（Noneの場合は自動選択）
        """
        self.model_id = model_id
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.pipeline = None
        
        print(f"Lucy Edit: デバイス {self.device} を使用")
    
    def load_pipeline(self):
        """パイプラインをロード"""
        if self.pipeline is not None:
            print("Lucy Edit: パイプラインは既にロード済みです")
            return
        
        try:
            from diffusers import LucyEditPipeline, AutoencoderKLWan
            
            print(f"Lucy Edit: モデルをロード中... ({self.model_id})")
            
            # VAEを別途ロード（float32推奨）
            vae = AutoencoderKLWan.from_pretrained(
                self.model_id,
                subfolder="vae",
                torch_dtype=torch.float32,
            )
            
            # メインパイプラインをロード（bfloat16推奨）
            self.pipeline = LucyEditPipeline.from_pretrained(
                self.model_id,
                vae=vae,
                torch_dtype=torch.bfloat16 if self.device == "cuda" else torch.float32,
            )
            self.pipeline.to(self.device)
            
            # VRAMを最大限活用するため、CPU offloadは使用しない
            # モデルを完全にGPUに載せる
            # self.pipeline.enable_model_cpu_offload()  # コメントアウト
            
            print("Lucy Edit: モデルのロードが完了しました")
            
        except ImportError:
            raise ImportError(
                "LucyEditPipelineが見つかりません。"
                "diffusersのgit版がインストールされているか確認してください。\n"
                "実行: uv add --force 'diffusers @ git+https://github.com/huggingface/diffusers'"
            )
        except Exception as e:
            raise RuntimeError(f"Lucy Editパイプラインのロードに失敗: {e}")
    
    def edit_video(
        self,
        input_video_path: str,
        prompt: str,
        output_path: str,
        negative_prompt: str = "",
        num_frames: int = None,
        fps: int = None,
        guidance_scale: float = 5.0,
        num_inference_steps: int = 30,
    ) -> tuple[str, tuple[int, int]]:
        """
        動画を編集
        
        Args:
            input_video_path: 入力動画のパス
            prompt: 編集プロンプト
            output_path: 出力パス
            negative_prompt: ネガティブプロンプト
            num_frames: フレーム数（Noneの場合は入力動画と同じ、デフォルト: None）
            fps: FPS（Noneの場合は入力動画と同じ、デフォルト: None）
            guidance_scale: ガイダンススケール（推奨: 5.0）
            num_inference_steps: 推論ステップ数
            
        Returns:
            (出力ファイルのパス, 元の解像度(width, height))
            
        Note:
            - Lucy Editは自動的に832x480にリサイズします
            - 入力動画は任意の解像度でOK
            - 元の解像度情報を返すので、SeedVR2で正しくアップスケール可能
            - num_frames/fpsをNoneにすると入力動画と同じ値を使用（推奨）
        """
        if self.pipeline is None:
            self.load_pipeline()
        
        if not os.path.exists(input_video_path):
            raise FileNotFoundError(f"入力動画が見つかりません: {input_video_path}")
        
        try:
            # 動画を読み込んで元の解像度・フレーム数・FPSを取得
            from diffusers.utils import load_video, export_to_video
            from PIL import Image
            import cv2
            
            # 元の動画の情報を取得
            cap = cv2.VideoCapture(input_video_path)
            original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            original_frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            original_fps = cap.get(cv2.CAP_PROP_FPS)
            cap.release()
            
            # num_framesがNoneの場合は入力動画と同じフレーム数を使用
            if num_frames is None:
                num_frames = original_frame_count
                print(f"フレーム数を入力動画から自動取得: {num_frames}フレーム")
            
            # fpsがNoneの場合は入力動画と同じFPSを使用
            if fps is None:
                fps = int(original_fps) if original_fps > 0 else 24
                print(f"FPSを入力動画から自動取得: {fps}fps")
            
            print(f"\n=== Lucy Edit処理開始 ===")
            print(f"入力: {input_video_path}")
            print(f"プロンプト: {prompt}")
            print(f"出力: {output_path}")
            print(f"元の解像度: {original_width}x{original_height}")
            print(f"元のフレーム数: {original_frame_count}フレーム")
            print(f"元のFPS: {original_fps:.2f}fps")
            print(f"処理パラメータ: frames={num_frames}, fps={fps}, guidance={guidance_scale}")
            
            def convert_video(video):
                """動画を832x480にリサイズ"""
                import numpy as np
                resized = []
                for frame in video[:num_frames]:
                    if isinstance(frame, Image.Image):
                        resized.append(frame.resize((832, 480)))
                    elif isinstance(frame, np.ndarray):
                        # numpy配列の場合
                        img = Image.fromarray(frame)
                        resized.append(img.resize((832, 480)))
                return resized
            
            video_frames = load_video(input_video_path, convert_method=convert_video)
            
            # 動画編集を実行
            result = self.pipeline(
                video=video_frames,
                prompt=prompt,
                negative_prompt=negative_prompt,
                height=480,
                width=832,
                num_frames=num_frames,
                guidance_scale=guidance_scale,
                num_inference_steps=num_inference_steps,
            )
            
            # 結果を保存
            output_dir = os.path.dirname(output_path)
            if output_dir:
                Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            # 動画をエクスポート
            export_to_video(result.frames[0], output_path, fps=fps)
            
            print(f"Lucy Edit: 編集完了 → {output_path}")
            print(f"元の解像度を保持: {original_width}x{original_height}")
            print(f"=== Lucy Edit処理完了 ===\n")
            
            return output_path, (original_width, original_height)
            
        except torch.cuda.OutOfMemoryError:
            raise RuntimeError(
                "VRAM不足エラー: num_framesを減らすか、より小さい動画で試してください。"
            )
        except Exception as e:
            raise RuntimeError(f"Lucy Edit処理中にエラーが発生: {e}")
    
    def unload_pipeline(self):
        """パイプラインをアンロードしてメモリを解放"""
        if self.pipeline is not None:
            del self.pipeline
            self.pipeline = None
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            print("Lucy Edit: パイプラインをアンロードしました")

