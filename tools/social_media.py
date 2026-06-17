import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("ブログ記事や文章から、各SNSに最適化された投稿文を自動生成します。")
    st.markdown("---")

    source_text = st.text_area(
        "元にするブログ記事・コンテンツを貼り付けてください",
        height=180,
        placeholder="ブログ記事の本文やタイトル・概要を貼り付けてください...",
        key="sns_source",
    )

    col1, col2 = st.columns(2)
    with col1:
        platforms = st.multiselect(
            "投稿するSNSを選択",
            ["X（Twitter）", "Instagram", "LinkedIn", "Facebook", "note", "Threads"],
            default=["X（Twitter）", "Instagram"],
            key="sns_platforms",
        )
    with col2:
        purpose = st.selectbox("投稿の目的", ["記事への誘導・拡散", "ブランディング・認知向上", "エンゲージメント獲得", "情報提供・教育"], key="sns_purpose")
        tone = st.selectbox("トーン", ["親しみやすい", "プロフェッショナル", "熱量高め・情熱的", "クール・シンプル"], key="sns_tone")

    url = st.text_input("記事のURL（任意）", placeholder="https://yourblog.com/article", key="sns_url")
    hashtag_count = st.slider("ハッシュタグの数", min_value=0, max_value=10, value=5, key="sns_hashtag")

    if st.button("SNS投稿を生成する", type="primary", use_container_width=True, key="sns_submit"):
        if not source_text.strip():
            st.warning("元にするコンテンツを入力してください。")
        elif not platforms:
            st.warning("投稿するSNSを1つ以上選択してください。")
        else:
            platform_specs = {
                "X（Twitter）": "140文字以内（日本語）。インパクトのある1文目で引きつける。改行を活用。",
                "Instagram": "本文は改行を使ってテンポよく。絵文字を適度に使用。最後にハッシュタグをまとめる。",
                "LinkedIn": "ビジネス向け。専門性と価値を前面に出す。400文字前後。",
                "Facebook": "親しみやすく情報量多め。リンクの説明を含める。400字前後。",
                "note": "記事の見どころを伝えるキャプション。200〜300字。",
                "Threads": "X（Twitter）に近いが少し長めでOK。会話的なトーン。",
            }
            selected_specs = "\n".join([f"- **{p}**: {platform_specs[p]}" for p in platforms])

            prompt = f"""あなたはSNSマーケティングの専門家です。以下のコンテンツをもとに、各SNSに最適化された投稿文を生成してください。

## 元のコンテンツ
<user_input>{source_text[:4000]}</user_input>
{f"記事URL: <user_input>{url}</user_input>" if url else ""}

## 投稿条件
- 目的: {purpose}
- トーン: {tone}
- ハッシュタグ数: {hashtag_count}個

## 各SNSの仕様
{selected_specs}

## 出力形式
各SNSについて見出しを付けて投稿文を出力してください。
ハッシュタグは関連性が高く拡散されやすいものを選んでください。
コピー&ペーストしてすぐ使えるよう、コードブロックは使わず素のテキストで出力してください。"""

            st.markdown("---")
            st.markdown("### 生成されたSNS投稿文")
            run_stream(prompt, api_key, model_name, "SNS投稿を生成中...")
