"""setup コマンド実装"""

import subprocess
import sys


def run_setup():
    """
    環境構築を実行
    
    setup_environment.pyスクリプトを実行して環境をセットアップする
    """
    print("環境構築を開始します...\n")
    
    try:
        # setup_environment.pyを実行
        result = subprocess.run(
            [sys.executable, "setup_environment.py"],
            check=True,
        )
        
        if result.returncode == 0:
            print("\n環境構築が正常に完了しました")
            return True
        else:
            print(f"\n環境構築が失敗しました（終了コード: {result.returncode}）")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"\nエラー: 環境構築中に問題が発生しました: {e}")
        return False
    except Exception as e:
        print(f"\n予期しないエラーが発生しました: {e}")
        return False

