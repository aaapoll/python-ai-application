import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("キーワードやジャンルを入力すると、読まれるブログ記事テーマを提案します。")
    st.markdown("---")

    with st.form("form_theme"):
        col1, col2 = st.columns(2)
        with col1:
            genre = st.text_input("ジャンル・カテゴリ", placeholder="例: ダイエット、副業、旅行、プログラミング")
            keyword = st.text_input("関連キーワード（任意）", placeholder="例: 初心者、節約、在宅")
        with col2:
            target = st.text_input("ターゲット読者（任意）", placeholder="例: 20代会社員、子育て中のママ")
            count = st.slider("提案数", min_value=5, max_value=20, value=10, step=5)

        tone = st.selectbox("記事のトーン", ["どちらでも", "役立つ・実用的", "エンタメ・面白い", "感情に訴える", "SEO重視"])
        submitted = st.form_submit_button("テーマを提案する", type="primary", use_container_width=True)

    if submitted:
        if not genre:
            st.warning("ジャンル・カテゴリを入力してください。")
        else:
            prompt = f"""あなたはブログコンテンツの専門家です。以下の条件でブログ記事のテーマを{count}個提案してください。

ジャンル: <user_input>{genre}</user_input>
{f"キーワード: <user_input>{keyword}</user_input>" if keyword else ""}
{f"ターゲット読者: <user_input>{target}</user_input>" if target else ""}
トーン: {tone}

各テーマについて以下の形式で出力してください：
1. **タイトル案**（30文字以内）
   - 概要: 記事の内容を1〜2文で説明
   - ポイント: このテーマが読まれる理由

読者の検索意図を意識し、具体的で魅力的なタイトルを提案してください。"""
            run_stream(prompt, api_key, model_name, "テーマを考えています...")
