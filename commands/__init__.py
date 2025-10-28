"""コマンド集約モジュール"""

from .setup import run_setup
from .process import run_process
from .batch_process import run_batch_process
from .generate_edits import run_generate_edits
from .batch_generate_edits import run_batch_generate_edits
from .upscale import run_upscale
from .batch_upscale import run_batch_upscale

__all__ = [
    "run_setup",
    "run_process",
    "run_batch_process",
    "run_generate_edits",
    "run_batch_generate_edits",
    "run_upscale",
    "run_batch_upscale",
]

