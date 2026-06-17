import streamlit as st
from utils.gemini_client import stream_generate


def _show_api_error(e: Exception):
    msg = str(e)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        if "limit: 0" in msg:
            st.error(
                "**このAPIキーは無料枠が0です（limit: 0）**\n\n"
                "Google Cloud の課金プロジェクトのAPIキーのため、無料枠がありません。\n\n"
                "**解決方法：** [Google AI Studio](https://aistudio.google.com/app/apikey) で新しいAPIキーを発行し、"
                "「新しいプロジェクトで作成」を選んでください。`AIza...` で始まるキーが取得できます。"
            )
        else:
            st.error(
                "**クォータ制限に達しました（429）**\n\n"
                "- サイドバーで別のモデルに切り替えてください\n"
                "- しばらく待ってから再試行してください（無料枠は翌日リセット）\n\n"
                "[使用量を確認する](https://ai.dev/rate-limit)"
            )
    elif "400" in msg or "INVALID_ARGUMENT" in msg:
        st.error(
            "**APIキーが無効です（400）**\n\n"
            "サイドバーで正しい Gemini API キーを入力してください。\n\n"
            "[APIキーを取得する](https://aistudio.google.com/app/apikey)"
        )
    elif "404" in msg or "NOT_FOUND" in msg:
        st.error(
            "**モデルが見つかりません（404）**\n\n"
            "サイドバーで別のモデルを選択してください。"
        )
    else:
        st.error("**予期しないエラーが発生しました。** しばらく待ってから再試行してください。")


def run_stream(prompt: str, api_key: str, model_name: str, spinner_text: str = "生成中...") -> str:
    result = ""
    with st.spinner(spinner_text):
        output = st.empty()
        try:
            for chunk in stream_generate(prompt, api_key=api_key, model_name=model_name):
                result += chunk
                output.markdown(result)
        except Exception as e:
            _show_api_error(e)
    return result
