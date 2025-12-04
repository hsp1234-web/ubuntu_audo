#!/bin/bash
cd "$(dirname "$0")"
# Check if already running
if pgrep -f "ubuntu_voice_input.main" > /dev/null; then
    echo "Application is already running."
    notify-send "語音輸入" "程式已經在執行中"
    exit 0
fi

source .venv/bin/activate
python -m ubuntu_voice_input.main
