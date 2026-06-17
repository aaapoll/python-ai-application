import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("テーマとキーワードを入力するだけで、構成付きのブログ記事を自動作成します。")
    st.markdown("---")

    with st.form("form_writer"):
        title = st.text_input("記事タイトル・テーマ *", placeholder="例: 初心者でもできる！副業で月5万円稼ぐ方法7選")
        keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: 副業, 在宅, 初心者, 稼ぎ方")

        col1, col2, col3 = st.columns(3)
        with col1:
            length = st.selectbox("文字数の目安", ["1000〜1500字", "1500〜2000字", "2000〜3000字", "3000〜4000字", "4000字以上"])
        with col2:
            tone = st.selectbox("文体・トーン", ["です・ます調（丁寧）", "だ・である調（硬め）", "フレンドリー・カジュアル", "専門的・解説風"])
        with col3:
            structure = st.selectbox("構成スタイル", ["標準（導入・本文・まとめ）", "PREP法", "問題提起→解決型", "ランキング形式", "Q&A形式"])

        target = st.text_input("ターゲット読者（任意）", placeholder="例: ブログ初心者の20代会社員")
        extra = st.text_area("追加の指示（任意）", placeholder="例: 具体的な数字を入れてください。体験談風にしてください。")
        submitted = st.form_submit_button("記事を執筆する", type="primary", use_container_width=True)

    if submitted:
        if not title:
            st.warning("記事タイトル・テーマを入力してください。")
        else:
            prompt = f"""あなたはプロのブログライターです。以下の条件でブログ記事を執筆してください。

## 記事情報
- タイトル・テーマ: <user_input>{title}</user_input>
{f"- キーワード: <user_input>{keywords}</user_input>" if keywords else ""}
{f"- ターゲット読者: <user_input>{target}</user_input>" if target else ""}
- 文字数の目安: {length}
- 文体: {tone}
- 構成スタイル: {structure}
{f"- 追加指示: <user_input>{extra}</user_input>" if extra else ""}

## 出力形式
- H2・H3見出しを使って構成する
- 導入文は読者の悩みや共感から始める
- 本文は具体的な情報・例・数字を含める
- まとめは行動を促すCTAで締める
- マークダウン形式で出力する

記事を執筆してください："""

            st.markdown("---")
            st.markdown("### 生成された記事")
            result = run_stream(prompt, api_key, model_name, "記事を執筆中...")

            if result:
                st.markdown("---")
                st.download_button(
                    label="記事をダウンロード（Markdown）",
                    data=result,
                    file_name="article.md",
                    mime="text/markdown",
                )
