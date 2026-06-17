import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("URLまたは本文を貼り付けると、読みやすさ・構成・SEO観点で分析・評価します。")
    st.markdown("---")

    tab1, tab2 = st.tabs(["📄 本文を貼り付ける", "🔗 URLから取得する"])
    article_text = ""

    with tab1:
        pasted = st.text_area("分析したい記事の本文", height=250, placeholder="ここに記事のテキストを貼り付けてください...", key="analyzer_text")
        if pasted:
            article_text = pasted

    with tab2:
        url = st.text_input("記事のURL", placeholder="https://example.com/article", key="analyzer_url")
        if st.button("URLから記事を取得", type="secondary", key="analyzer_fetch"):
            if url:
                try:
                    import requests
                    from bs4 import BeautifulSoup
                    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                    with st.spinner("ページを取得中..."):
                        resp = requests.get(url, headers=headers, timeout=10)
                        resp.raise_for_status()
                        soup = BeautifulSoup(resp.content, "html.parser")
                        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                            tag.decompose()
                        fetched = soup.get_text(separator="\n", strip=True)[:8000]
                        st.session_state["analyzer_fetched"] = fetched
                        st.success(f"取得完了（{len(fetched)}文字）")
                except Exception:
                    st.error("ページの取得に失敗しました。URLを確認してから再試行してください。")
            else:
                st.warning("URLを入力してください。")

        if "analyzer_fetched" in st.session_state:
            article_text = st.session_state["analyzer_fetched"]
            st.text_area("取得した本文（プレビュー）", value=article_text[:500] + "...", height=150, disabled=True, key="analyzer_preview")

    st.markdown("---")
    analysis_type = st.multiselect(
        "分析項目を選択",
        ["読みやすさ・文体", "構成・見出し", "SEO観点", "コンテンツの質", "改善提案"],
        default=["読みやすさ・文体", "構成・見出し", "SEO観点", "改善提案"],
        key="analyzer_items",
    )

    if st.button("記事を分析する", type="primary", use_container_width=True, key="analyzer_submit"):
        if not article_text:
            st.warning("記事の本文を入力またはURLから取得してください。")
        elif not analysis_type:
            st.warning("分析項目を1つ以上選択してください。")
        else:
            prompt = f"""あなたはブログ・コンテンツマーケティングの専門家です。
以下の記事を分析し、指定された項目について詳細なフィードバックを提供してください。

## 分析対象記事
<user_input>{article_text[:6000]}</user_input>

## 分析項目
{chr(10).join(f"- {item}" for item in analysis_type)}

## 出力形式
各分析項目について：
- **評価スコア（5点満点）** と総評
- 良かった点（具体的に）
- 改善点（具体的に）

最後に **総合評価と優先度の高い改善アクション3つ** をまとめてください。"""

            st.markdown("### 分析結果")
            run_stream(prompt, api_key, model_name, "記事を分析中...")
