# AI 二手教科書交換平台

同學輸入一句話刊登想賣的二手教科書（例如「微積分課本八成新，賣 300 元」），系統會透過 AI 自動判斷書名、科目類別、書況與價格並存入 SQLite 資料庫。買家可依類別查詢未售出的書籍，賣家也可將書籍標記為已售出。

## 環境需求

- Python 3.10 以上
- Groq 免費 API Key（模型：`openai/gpt-oss-20b`）

## 安裝與啟動

1. 安裝相依套件：

   ```bash
   pip install -r requirements.txt
   ```

2. 複製 `.env.example` 為 `.env`，並填入你的 Groq API Key（**請勿將 `.env` commit 到 GitHub**）：

   ```bash
   cp .env.example .env
   ```

   編輯 `.env`：

   ```env
   GROQ_API_KEY=gsk_你的實際金鑰
   ```

3. 啟動 Gradio 網頁介面：

   ```bash
   python app.py
   ```

4. 開啟終端機顯示的本機網址（預設 `http://127.0.0.1:7860`）。

## 系統架構

| 檔案 | 職責 | 負責內容 |
| --- | --- | --- |
| `config.py` | 設定 | 科目類別、書況清單、預設值、字數上限、價格範圍、模型名稱與資料庫檔名（不含任何邏輯） |
| `ai_service.py` | AI 呼叫與解讀 | 讀取 API key、呼叫 Groq、將 AI 回覆解析成欄位，並提供假的 AI 供測試使用（不含 SQL 與畫面） |
| `database.py` | 資料 | 所有 SQLite SQL 操作：建表、新增、查詢未售出書籍、依編號查詢、標記售出（不含商業規則與 AI 呼叫） |
| `service.py` | 應用邏輯 | 刊登與售出的各項檢查及訊息、價格範圍驗證、書況預設值、排序規則與防重複售出（不含 SQL、`import groq`、`import gradio`） |
| `app.py` | 介面 | Gradio 網頁畫面（刊登二手書、查詢、標記已售出）（不含 SQL、呼叫 Groq 與商業規則） |