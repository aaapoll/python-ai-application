import streamlit as st
import sys, os
sys.path.append(os.path.dirname(__file__))
from utils.sidebar import render_sidebar
from tools import (
    theme_generator,
    article_writer,
    article_analyzer,
    summarizer,
    seo_assistant,
    text_editor,
    social_media,
    shareholder_benefits,
    dividend_search,
    buy_sell_judgment,
)

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

api_key, model_name = render_sidebar()

st.title("✍️ AI ライティングツール")

tabs = st.tabs([
    "🎯 テーマ提案",
    "✍️ 記事執筆",
    "🔍 記事分析",
    "📝 文章要約",
    "🔑 SEO",
    "✏️ 文章編集",
    "📱 SNS投稿",
    "🎁 株主優待",
    "💰 高配当株サーチ",
    "📈 買い時売り時判定",
])

with tabs[0]:
    theme_generator.render(api_key, model_name)
with tabs[1]:
    article_writer.render(api_key, model_name)
with tabs[2]:
    article_analyzer.render(api_key, model_name)
with tabs[3]:
    summarizer.render(api_key, model_name)
with tabs[4]:
    seo_assistant.render(api_key, model_name)
with tabs[5]:
    text_editor.render(api_key, model_name)
with tabs[6]:
    social_media.render(api_key, model_name)
with tabs[7]:
    shareholder_benefits.render(api_key, model_name)
with tabs[8]:
    dividend_search.render(api_key, model_name)
with tabs[9]:
    buy_sell_judgment.render(api_key, model_name)
