#!/bin/bash
# FFmpegインストールスクリプト

echo "=========================================="
echo "FFmpegインストール"
echo "=========================================="

# OSを検出
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    if command -v apt-get &> /dev/null; then
        # Debian/Ubuntu
        echo "Ubuntuを検出しました"
        echo "FFmpegをインストール中..."
        sudo apt-get update
        sudo apt-get install -y ffmpeg
    elif command -v yum &> /dev/null; then
        # RHEL/CentOS
        echo "RHEL/CentOSを検出しました"
        echo "FFmpegをインストール中..."
        sudo yum install -y ffmpeg
    elif command -v dnf &> /dev/null; then
        # Fedora
        echo "Fedoraを検出しました"
        echo "FFmpegをインストール中..."
        sudo dnf install -y ffmpeg
    else
        echo "サポートされていないLinuxディストリビューションです"
        echo "手動でFFmpegをインストールしてください:"
        echo "https://ffmpeg.org/download.html"
        exit 1
    fi
elif [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    if command -v brew &> /dev/null; then
        echo "macOSを検出しました"
        echo "FFmpegをインストール中..."
        brew install ffmpeg
    else
        echo "Homebrewが見つかりません"
        echo "Homebrewをインストールしてください:"
        echo "/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
else
    echo "サポートされていないOSです"
    echo "手動でFFmpegをインストールしてください:"
    echo "https://ffmpeg.org/download.html"
    exit 1
fi

# インストール確認
if command -v ffmpeg &> /dev/null; then
    echo ""
    echo "✓ FFmpegのインストールが完了しました"
    echo "バージョン:"
    ffmpeg -version | head -1
else
    echo ""
    echo "❌ FFmpegのインストールに失敗しました"
    exit 1
fi

echo "=========================================="

