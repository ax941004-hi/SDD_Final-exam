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
