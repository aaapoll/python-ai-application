import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("記事テーマからキーワード・タイトル・メタディスクリプション・FAQなどSEO対策をまとめて提案します。")
    st.markdown("---")

    with st.form("form_seo"):
        topic = st.text_input("記事テーマ・ジャンル *", placeholder="例: 初心者向けのWordPressブログの始め方")
        article = st.text_area("記事の概要・本文（任意）", height=120, placeholder="記事の内容を貼り付けると、より精度の高い提案ができます...")

        col1, col2 = st.columns(2)
        with col1:
            target = st.text_input("ターゲット読者", placeholder="例: ブログを始めたい30代の会社員")
            region = st.selectbox("対象地域", ["日本", "グローバル（英語圏）", "アジア"])
        with col2:
            purpose = st.selectbox("記事の目的", ["情報提供・教育", "商品・サービス紹介", "集客・リード獲得", "ブランディング"])
            items = st.multiselect(
                "提案してほしい項目",
                ["メインキーワード", "関連キーワード・LSIキーワード", "タイトルタグ案（3パターン）",
                 "メタディスクリプション", "見出し構成案（H2/H3）", "FAQ（よくある質問）", "内部リンク・関連記事案"],
                default=["メインキーワード", "関連キーワード・LSIキーワード", "タイトルタグ案（3パターン）",
                         "メタディスクリプション", "FAQ（よくある質問）"],
            )

        submitted = st.form_submit_button("SEO提案を生成する", type="primary", use_container_width=True)

    if submitted:
        if not topic:
            st.warning("記事テーマを入力してください。")
        elif not items:
            st.warning("提案してほしい項目を選択してください。")
        else:
            prompt = f"""あなたはSEOの専門家です。以下の情報をもとに、SEO対策に必要な要素を提案してください。

## 記事情報
- テーマ: <user_input>{topic}</user_input>
{f"- ターゲット読者: <user_input>{target}</user_input>" if target else ""}
- 対象地域: {region}
- 記事の目的: {purpose}
{f"- 記事の概要/本文（抜粋）: <user_input>{article[:2000]}</user_input>" if article else ""}

## 提案してほしい項目
{chr(10).join(f"- {item}" for item in items)}

## 出力形式
各項目を見出し付きで、具体的かつ実用的に提案してください。
キーワードは検索ボリュームや競合度の観点も考慮してください。
タイトルは32〜40文字以内、メタディスクリプションは120字以内を目安にしてください。"""

            st.markdown("### SEO提案レポート")
            result = run_stream(prompt, api_key, model_name, "SEO提案を生成中...")

            if result:
                st.markdown("---")
                st.download_button(
                    label="SEOレポートをダウンロード",
                    data=result,
                    file_name="seo_report.md",
                    mime="text/markdown",
                )
