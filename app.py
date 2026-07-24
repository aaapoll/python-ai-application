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
    rakuten_room,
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
    "🛍️ 楽天ROOM",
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
    rakuten_room.render(api_key, model_name)
