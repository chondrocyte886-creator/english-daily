# English Daily — 每日英文練習 App

輸入一個關鍵字，App 會自動抓取題材，產生四種每日練習：

- 📰 **新聞閱讀** — Google News 即時英文新聞
- 🔤 **單字片語** — 從今日新聞抽詞，附釋義與例句
- 💬 **每日一句** — 免費名言佳句
- 🎧 **聽力影片** — 相關 YouTube 英文影片

全部使用免費、不需 API 金鑰的公開來源，可直接部署上線，手機、電腦都能開。

---

## 本機試跑（選用）

```bash
pip install -r requirements.txt
streamlit run app.py
```

瀏覽器會自動開啟 `http://localhost:8501`。

---

## 上線部署到 Streamlit Cloud（免費，推薦）

只要這三個檔案：`app.py`、`requirements.txt`、`.streamlit/config.toml`

### 步驟 1：上傳到 GitHub

1. 到 https://github.com 註冊／登入，按右上角 **+ → New repository**。
2. 取個名字（例如 `english-daily`），設為 **Public**，按 **Create repository**。
3. 在新頁面點 **uploading an existing file**，把這個資料夾裡的所有檔案拖進去，按 **Commit changes**。
   - 注意：`.streamlit` 資料夾也要一起上傳。

### 步驟 2：一鍵部署

1. 到 https://share.streamlit.io ，用 GitHub 帳號登入。
2. 按 **Create app → Deploy a public app from GitHub**。
3. 選擇剛剛的 repository，Main file path 填 `app.py`，按 **Deploy**。
4. 等一兩分鐘，就會得到一個專屬網址（像 `https://english-daily.streamlit.app`），手機加到主畫面就能每天打開練習。

之後你只要在 GitHub 改檔案，網站會自動更新。

---

## 使用方式

1. 左側輸入**題材關鍵字**（例如 `technology`、`climate`、`travel`、`health`、`AI`）。
2. 勾選想練的模組。
3. 按 **🔄 換一批新題材** 可立即抓新內容；否則每 12 小時自動更新一次。

---

## 常見問題

**某個模組顯示「抓不到資料」？**
換個常見的英文關鍵字再試。少數冷門關鍵字可能沒有對應新聞或影片。

**想換練習內容（例如多益、雅思題型）？**
告訴我，我可以再幫你加模組或調整題材來源。

---

## 資料來源

Google News RSS、dictionaryapi.dev、ZenQuotes、YouTube 搜尋 — 皆為免費公開來源，無需註冊或金鑰。
