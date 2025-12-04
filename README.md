# Ubuntu Voice Input (SenseVoice)

Ubuntu 桌面環境的高準確度離線語音輸入工具，使用 **SenseVoice** 引擎。

## ✨ 功能特色

- **� 高準確度**：使用 SenseVoiceSmall 模型，中文辨識率高達 90% 以上。
- **🇹🇼 繁體支援**：原生支援繁體中文輸出（自動簡轉繁）。
- **🎤 完全離線**：所有運算皆在本機執行，保護隱私，不需網路。
- **📋 可靠輸入**：使用剪貼簿貼上 (Ctrl+V) 機制，確保相容性。
- **� 自動啟動**：支援開機自動在背景執行。

---

## 🛠️ 安裝說明

### 1. 系統依賴
```bash
sudo apt install python3-venv portaudio19-dev xclip
```
*注意：`xclip` 用於剪貼簿操作，必須安裝。*

### 2. 安裝專案
```bash
# 進入目錄
cd ubuntu_voice_input

# 建立虛擬環境
python3 -m venv .venv
source .venv/bin/activate

# 安裝 Python 套件
pip install -e .
```

---

## 📖 使用指南

### 啟動程式
程式預設會隨系統自動啟動。若需手動啟動：

**方法 1：快捷鍵**
按 **`Ctrl + Alt + H`** (需先執行過 setup_shortcut.py)

**方法 2：終端機**
```bash
./start.sh
```

### 語音輸入
1. **點擊輸入框**：確保游標在您想輸入文字的地方。
2. **開始錄音**：按 **`Alt + H`**。
3. **說話**：支援中英混合、長句。
4. **停止錄音**：說完後，再按一次 **`Alt + H`**。
5. **等待輸出**：約 0.5 - 1 秒後，文字會自動**貼上**。

---

## ⚙️ 管理與維護

專案目錄：`/home/sp/AUDO_INPUT/ubuntu_voice_input`

### 常用腳本

| 腳本 | 功能 | 指令 |
|------|------|------|
| **啟動** | 啟動程式 (若已執行則忽略) | `./start.sh` |
| **停止** | 停止正在執行的程式 | `./stop.sh` |
| **設定快捷鍵** | 設定 GNOME 系統快捷鍵 | `python setup_shortcut.py` |

### 查看日誌 (Debug)
若遇到問題，請先停止程式，然後在終端機手動執行以查看輸出：

```bash
./stop.sh
./start.sh
```
此時終端機將顯示詳細的運行日誌。

---

## 📝 開發日誌

### 2025-12-05: SenseVoice 整合與優化
- **引擎更換**：從 Vosk/Whisper 切換至 **SenseVoice**，大幅提升準確度與速度。
- **輸入優化**：改用 `pyperclip` + `xclip` 實作剪貼簿貼上，解決 Linux 下中文輸入問題。
- **流程簡化**：移除不穩定的即時串流模式，回歸最可靠的「錄完再辨識」單一模式 (Alt+H)。
- **系統整合**：新增 `start.sh`, `stop.sh` 及開機自動啟動功能。

---

## 專案結構
```
ubuntu_voice_input/
├── src/ubuntu_voice_input/
│   ├── stt/             # 語音辨識核心 (SenseVoiceBackend)
│   ├── audio/           # 錄音控制
│   ├── output/          # 文字輸出 (Typer/Clipboard)
│   ├── pipeline/        # 流程控制 (Session)
│   └── ui/              # 快捷鍵監聽
├── start.sh             # 啟動腳本
├── stop.sh              # 停止腳本
├── setup_shortcut.py    # 系統快捷鍵設定工具
└── pyproject.toml       # 專案依賴設定
```
