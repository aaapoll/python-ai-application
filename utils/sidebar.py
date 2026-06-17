import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

_PLACEHOLDER = "your_gemini_api_key_here"

MODELS = {
    "gemini-3.1-flash-lite  （軽量・推奨）": "gemini-3.1-flash-lite",
    "gemini-3.5-flash       （標準）": "gemini-3.5-flash",
    "gemini-2.5-flash       （高品質）": "gemini-2.5-flash",
}


def render_sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.markdown("### ⚙️ 設定")

        env_key = os.getenv("GEMINI_API_KEY", "")
        if "gemini_api_key" not in st.session_state:
            st.session_state["gemini_api_key"] = "" if env_key == _PLACEHOLDER else env_key

        st.text_input(
            "Gemini API キー",
            type="password",
            placeholder="AIza...",
            key="gemini_api_key",
        )

        api_key = st.session_state.get("gemini_api_key", "")
        if api_key:
            st.success("APIキー設定済み ✓")
        else:
            st.warning("APIキーを入力してください")
            st.markdown("[APIキーを取得する →](https://aistudio.google.com/app/apikey)")

        st.markdown("---")
        st.markdown("### 🤖 モデル選択")
        model_label = st.selectbox(
            "使用するモデル",
            list(MODELS.keys()),
            index=0,
        )
        model_name = MODELS[model_label]
        st.caption("クォータエラーが出たら別モデルに切り替えてください")
        st.markdown("---")

    return api_key, model_name
