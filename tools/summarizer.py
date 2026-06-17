import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("長い文章を、指定した形式・長さでわかりやすく要約します。")
    st.markdown("---")

    text = st.text_area("要約したい文章を貼り付けてください", height=250, placeholder="ここに要約したい文章を貼り付けてください...", key="sum_text")

    col1, col2, col3 = st.columns(3)
    with col1:
        summary_type = st.selectbox("要約スタイル", ["文章形式", "箇条書き（ポイント）", "3行まとめ", "1行要約", "Q&A形式"], key="sum_type")
    with col2:
        length = st.selectbox("要約の長さ", ["短め（100字以内）", "普通（200〜300字）", "長め（400〜500字）", "詳細（500字以上）"], key="sum_length")
    with col3:
        audience = st.selectbox("読み手レベル", ["一般向け", "専門家向け", "小学生でもわかるように", "ビジネス向け"], key="sum_audience")

    lang = st.selectbox("出力言語", ["日本語（そのまま）", "英語に翻訳して要約", "やさしい日本語に変換"], key="sum_lang")

    if st.button("要約する", type="primary", use_container_width=True, key="sum_submit"):
        if not text.strip():
            st.warning("要約したい文章を入力してください。")
        else:
            length_map = {
                "短め（100字以内）": "100字以内",
                "普通（200〜300字）": "200〜300字",
                "長め（400〜500字）": "400〜500字",
                "詳細（500字以上）": "500字以上",
            }
            lang_map = {
                "日本語（そのまま）": "日本語で出力してください。",
                "英語に翻訳して要約": "英語で出力してください。",
                "やさしい日本語に変換": "小学生でもわかるやさしい日本語で出力してください。",
            }

            prompt = f"""以下の文章を要約してください。

## 要約条件
- スタイル: {summary_type}
- 長さ: {length_map[length]}
- 読み手: {audience}
- {lang_map[lang]}

## 対象文章
<user_input>{text[:8000]}</user_input>

要約を出力してください："""

            st.markdown("---")
            st.markdown("### 要約結果")
            result = run_stream(prompt, api_key, model_name, "要約中...")

            if result:
                st.markdown("---")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("元の文字数", f"{len(text):,} 字")
                with col_b:
                    st.metric("要約後の文字数", f"{len(result):,} 字")
