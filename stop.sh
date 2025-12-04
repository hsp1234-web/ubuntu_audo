#!/bin/bash
# 停止語音輸入程式

if pgrep -f "ubuntu_voice_input.main" > /dev/null; then
    echo "正在停止語音輸入程式..."
    pkill -f "ubuntu_voice_input.main"
    echo "✅ 程式已停止"
    notify-send "語音輸入" "程式已停止"
else
    echo "⚠️ 程式未執行"
fi
