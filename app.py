# -*- coding: utf-8 -*-
"""
English Daily —— 每日英文練習 App
================================
輸入關鍵字，自動抓取題材，產生四種每日練習：
  1. 英文新聞閱讀（Google News）
  2. 單字／片語（從新聞抽詞 + 免費字典 API）
  3. 每日一句／佳句（免費名言 API）
  4. 聽力／影片（YouTube 搜尋結果）

全部使用免費、不需 API 金鑰的來源，可直接部署到 Streamlit Cloud。
"""

import datetime
import html
import random
import re
import urllib.parse

import feedparser
import requests
import streamlit as st

# ----------------------------------------------------------------------------
# 基本設定
# ----------------------------------------------------------------------------
st.set_page_config(page_title="English Daily 每日英文練習", page_icon="📖", layout="wide")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0 Safari/537.36"
    )
}
REQUEST_TIMEOUT = 12

# 一天內快取，達到「每天自動換新題材」的效果
CACHE_TTL = 60 * 60 * 12  # 12 小時

# 常見的停用詞，抽單字時略過
STOPWORDS = set(
    """a an the and or but if then else when while for to of in on at by with as is are was were
    be been being this that these those it its he she they them you your we our i my me his her their
    has have had do does did will would can could should may might must not no nor so than too very
    just from into over under after before about above below up down out off again further once here
    there all any both each few more most other some such only own same who whom which what whose how
    why where new news say says said get got make made one two three time year years day days week
    weeks month months according report reports also amid via per""".split()
)


# ----------------------------------------------------------------------------
# 資料抓取函式（皆有快取與錯誤處理）
# ----------------------------------------------------------------------------
@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_news(keyword: str, limit: int = 8):
    """用 Google News RSS 依關鍵字抓英文新聞，免金鑰。"""
    q = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries[:limit]:
        summary = re.sub("<[^<]+?>", "", entry.get("summary", ""))  # 去 HTML 標籤
        items.append(
            {
                "title": html.unescape(entry.get("title", "")),
                "summary": html.unescape(summary).strip(),
                "link": entry.get("link", ""),
                "source": entry.get("source", {}).get("title", "")
                if entry.get("source")
                else "",
                "published": entry.get("published", ""),
            }
        )
    return items


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def define_word(word: str):
    """用免費字典 API 查單字（免金鑰）。回傳 dict 或 None。"""
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{urllib.parse.quote(word)}"
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if r.status_code != 200:
            return None
        data = r.json()[0]
        phonetic = data.get("phonetic", "")
        meanings = []
        for m in data.get("meanings", [])[:2]:
            pos = m.get("partOfSpeech", "")
            defs = m.get("definitions", [])
            if defs:
                meanings.append(
                    {
                        "pos": pos,
                        "definition": defs[0].get("definition", ""),
                        "example": defs[0].get("example", ""),
                    }
                )
        return {"word": word, "phonetic": phonetic, "meanings": meanings}
    except Exception:
        return None


def extract_keywords_from_news(news_items, max_words: int = 12):
    """從新聞標題抽出較不常見、值得學的英文單字。"""
    text = " ".join(item["title"] for item in news_items)
    words = re.findall(r"[A-Za-z][A-Za-z\-']{4,}", text)  # 5 字以上
    seen, picked = set(), []
    for w in words:
        lw = w.lower()
        if lw in STOPWORDS or lw in seen:
            continue
        seen.add(lw)
        picked.append(lw)
    random.shuffle(picked)
    return picked[:max_words]


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_quote():
    """抓每日佳句，多來源 fallback，皆免金鑰。"""
    # 來源 1：ZenQuotes
    try:
        r = requests.get("https://zenquotes.io/api/random", headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if r.status_code == 200:
            d = r.json()[0]
            if d.get("q"):
                return {"text": d["q"].strip(), "author": d.get("a", "Unknown")}
    except Exception:
        pass
    # 來源 2：Quotable
    try:
        r = requests.get("https://api.quotable.io/random", headers=HEADERS, timeout=REQUEST_TIMEOUT, verify=False)
        if r.status_code == 200:
            d = r.json()
            if d.get("content"):
                return {"text": d["content"].strip(), "author": d.get("author", "Unknown")}
    except Exception:
        pass
    # 最後保底
    return {
        "text": "The secret of getting ahead is getting started.",
        "author": "Mark Twain",
    }


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_youtube(keyword: str, limit: int = 4):
    """抓 YouTube 搜尋結果的影片 ID（解析頁面，免金鑰）。"""
    try:
        q = urllib.parse.quote(f"{keyword} english")
        # sp=EgIQAQ%3D%3D 代表只篩選「影片」
        url = f"https://www.youtube.com/results?search_query={q}&sp=EgIQAQ%253D%253D"
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        ids = re.findall(r'"videoId":"([\w-]{11})"', r.text)
        seen, out = set(), []
        for vid in ids:
            if vid not in seen:
                seen.add(vid)
                out.append(vid)
            if len(out) >= limit:
                break
        return out
    except Exception:
        return []


# ----------------------------------------------------------------------------
# 介面
# ----------------------------------------------------------------------------
st.title("📖 English Daily — 每日英文練習")
st.caption(f"今天是 {datetime.date.today().isoformat()} ｜ 輸入關鍵字，自動產生今日練習")

with st.sidebar:
    st.header("⚙️ 設定")
    keyword = st.text_input("題材關鍵字", value="technology", help="例如 technology、climate、travel、AI")
    modules = st.multiselect(
        "要練習的模組",
        ["📰 新聞閱讀", "🔤 單字片語", "💬 每日一句", "🎧 聽力影片"],
        default=["📰 新聞閱讀", "🔤 單字片語", "💬 每日一句", "🎧 聽力影片"],
    )
    if st.button("🔄 換一批新題材"):
        st.cache_data.clear()
        st.rerun()
    st.markdown("---")
    st.caption("資料每 12 小時自動更新；按上方按鈕可立即換新。")

if not keyword.strip():
    st.info("請在左側輸入一個題材關鍵字開始練習。")
    st.stop()

# 先抓新聞，供新聞模組與單字模組共用
with st.spinner("正在抓取今日題材…"):
    news_items = fetch_news(keyword)

tabs = st.tabs(modules) if modules else []

for tab, name in zip(tabs, modules):
    with tab:
        # -------------------- 新聞閱讀 --------------------
        if name == "📰 新聞閱讀":
            if not news_items:
                st.warning("這個關鍵字暫時抓不到新聞，換個關鍵字試試。")
            for i, item in enumerate(news_items, 1):
                st.subheader(f"{i}. {item['title']}")
                meta = " ｜ ".join(x for x in [item["source"], item["published"]] if x)
                if meta:
                    st.caption(meta)
                if item["summary"]:
                    st.write(item["summary"])
                st.markdown(f"[🔗 閱讀全文]({item['link']})")
                st.divider()

        # -------------------- 單字片語 --------------------
        elif name == "🔤 單字片語":
            st.write("從今日新聞挑出的單字，點開看釋義與例句：")
            words = extract_keywords_from_news(news_items)
            if not words:
                st.warning("目前沒有可抽取的單字，換個關鍵字試試。")
            for w in words:
                info = define_word(w)
                label = w
                if info and info.get("phonetic"):
                    label = f"{w}  {info['phonetic']}"
                with st.expander(label):
                    if not info or not info["meanings"]:
                        st.write("（字典查無此字，可當作專有名詞記憶）")
                    else:
                        for m in info["meanings"]:
                            st.markdown(f"**{m['pos']}** — {m['definition']}")
                            if m["example"]:
                                st.caption(f"例：{m['example']}")

        # -------------------- 每日一句 --------------------
        elif name == "💬 每日一句":
            q = fetch_quote()
            st.markdown(f"> ### “{q['text']}”")
            st.markdown(f"— **{q['author']}**")
            st.markdown("---")
            st.caption("練習：先朗讀三遍，再試著默寫，最後把生字查清楚。")

        # -------------------- 聽力影片 --------------------
        elif name == "🎧 聽力影片":
            st.write(f"關鍵字「{keyword}」的相關英文影片，邊看邊練聽力：")
            video_ids = fetch_youtube(keyword)
            if not video_ids:
                st.warning("暫時抓不到影片，換個關鍵字試試。")
            cols = st.columns(2)
            for idx, vid in enumerate(video_ids):
                with cols[idx % 2]:
                    st.video(f"https://www.youtube.com/watch?v={vid}")

st.markdown("---")
st.caption("English Daily ｜ 資料來源：Google News、dictionaryapi.dev、ZenQuotes、YouTube（皆為免費公開來源）")
