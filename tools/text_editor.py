import streamlit as st
from utils.ui_helpers import run_stream


def render(api_key: str, model_name: str):
    st.caption("文章の誤字修正・表現改善・トーン変更など、文章の品質を高めます。")
    st.markdown("---")

    text = st.text_area("編集したい文章を入力してください", height=220, placeholder="ここに文章を貼り付けてください...", key="editor_text")

    edit_mode = st.selectbox(
        "編集モード",
        [
            "🔍 誤字脱字・文法チェック",
            "✨ 全体的な表現改善（読みやすく）",
            "📈 SEO向けに書き直す",
            "🎯 説得力・訴求力を高める",
            "😊 フレンドリー・カジュアルなトーンに変更",
            "👔 フォーマル・プロフェッショナルなトーンに変更",
            "📖 やさしい言葉に書き直す（わかりやすく）",
            "✂️ 冗長な表現を削ってコンパクトに",
            "🌏 英語に翻訳・校正",
        ],
        key="editor_mode",
    )

    col1, col2 = st.columns(2)
    with col1:
        show_diff = st.checkbox("変更箇所を説明してもらう", value=True, key="editor_diff")
    with col2:
        custom = st.text_input("追加の指示（任意）", placeholder="例: 敬語を統一してください", key="editor_custom")

    if st.button("文章を編集する", type="primary", use_container_width=True, key="editor_submit"):
        if not text.strip():
            st.warning("編集したい文章を入力してください。")
        else:
            mode_instructions = {
                "🔍 誤字脱字・文法チェック": "誤字脱字・文法ミスを修正してください。意味は変えないでください。",
                "✨ 全体的な表現改善（読みやすく）": "文章全体の読みやすさ・流れを改善してください。余計な繰り返しや曖昧な表現を整理してください。",
                "📈 SEO向けに書き直す": "検索エンジンに評価されやすいよう、キーワードを自然に含めながら読みやすく書き直してください。",
                "🎯 説得力・訴求力を高める": "読者を引き付け、行動を促すような説得力のある文章に書き直してください。",
                "😊 フレンドリー・カジュアルなトーンに変更": "親しみやすくカジュアルなトーンに書き直してください（です・ます調は維持しつつ、堅苦しさをなくす）。",
                "👔 フォーマル・プロフェッショナルなトーンに変更": "ビジネス文書として適切な、フォーマルで丁寧な文体に書き直してください。",
                "📖 やさしい言葉に書き直す（わかりやすく）": "専門用語を避け、誰でも理解できるやさしい言葉に書き直してください。",
                "✂️ 冗長な表現を削ってコンパクトに": "意味を保ちながら、冗長な部分を削ってできるだけコンパクトにしてください。",
                "🌏 英語に翻訳・校正": "自然な英語に翻訳してください。",
            }

            diff_instruction = "\n最後に「## 変更のポイント」として主な変更箇所を箇条書きで説明してください。" if show_diff else ""

            prompt = f"""あなたはプロのライター・校正者です。以下の文章を指示に従って編集してください。

## 編集指示
{mode_instructions[edit_mode]}
{f"追加指示: <user_input>{custom}</user_input>" if custom else ""}

## 元の文章
<user_input>{text}</user_input>

## 出力形式
まず「## 編集後の文章」として編集済みの文章を出力してください。{diff_instruction}"""

            col_orig, col_edited = st.columns(2)
            with col_orig:
                st.markdown("### 元の文章")
                st.text_area("", value=text, height=300, disabled=True, label_visibility="collapsed", key="editor_orig_display")
            with col_edited:
                st.markdown("### 編集後")
                run_stream(prompt, api_key, model_name, "編集中...")
