# AI 圓桌會議

在 Telegram 問一個問題，ChatGPT、Claude、Gemini 各自回答、匿名互評，再整理成一份結論。

- 在自己的 Windows 電腦上執行，使用官方命令列工具（codex、claude、agy）和自己的訂閱登入，不使用付費 API 金鑰。
- 機器人密碼（token）和會議紀錄只存在自己的電腦，不在這裡。

## 檔案
- `roundtable.bat`：主程式，下載後按兩下執行
- `version.json`：最新版本號、檢查碼和更新內容，`/update` 會讀取
- `src/`：原始碼和打包工具
- `tests/`：模擬測試

## 發布新版
1. 修改 `src/bot.ps1`，並調高 `$Version`
2. 執行 `python3 src/build.py src/bot.ps1 . "更新內容"`
3. 跑過 `tests/` 再推送到 `main`

`src/build.py` 裡的批次檔開頭不能改，否則舊版無法自動更新。
