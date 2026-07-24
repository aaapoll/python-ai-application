from datetime import datetime, timedelta

import streamlit as st

from utils.ui_helpers import run_stream
from utils.threads_queue import load_queue, add_post, delete_post
from utils.threads_client import ThreadsClient, ThreadsAuthError, ThreadsPostError, has_saved_session


def _render_session_status():
    if has_saved_session():
        st.success("ログインセッション: 保存済み ✓")
    else:
        st.warning(
            "ログインセッションが未設定です。ターミナルで `python threads_login.py` を実行し、"
            "一度だけログインしてください（2段階認証が出た場合はブラウザ上で完了させてください）。"
        )
    st.caption(
        "※ Threads には公式投稿APIを使わず、ブラウザ自動操作でログイン・投稿します。"
        "Threads側の利用規約・UI変更により動作しなくなる場合があります。"
    )


def _render_queue():
    queue = load_queue()
    pending = [p for p in queue if p["status"] == "pending"]
    others = [p for p in queue if p["status"] != "pending"]

    if not queue:
        st.caption("スケジュール登録された投稿はありません。")
        return

    if pending:
        st.markdown("**予約中**")
        for p in pending:
            with st.container(border=True):
                cols = st.columns([5, 2, 1])
                cols[0].markdown(p["content"][:120] + ("..." if len(p["content"]) > 120 else ""))
                cols[1].caption(f"投稿予定: {p['scheduled_at'][:16].replace('T', ' ')}")
                if cols[2].button("削除", key=f"del_{p['id']}"):
                    delete_post(p["id"])
                    st.rerun()

    if others:
        with st.expander(f"履歴（投稿済み・失敗） {len(others)}件"):
            for p in sorted(others, key=lambda x: x.get("posted_at") or x["created_at"], reverse=True)[:20]:
                status_label = "✅ 投稿済み" if p["status"] == "posted" else "❌ 失敗"
                st.markdown(f"{status_label} — {p['content'][:80]}")
                if p.get("error"):
                    st.caption(f"エラー: {p['error']}")


def render(api_key: str, model_name: str):
    st.caption("Threads向けの投稿文をAIで生成し、その場で投稿するか、日時を指定して自動投稿を予約します。")
    st.markdown("---")

    _render_session_status()
    st.markdown("---")

    st.markdown("### 1. 投稿文を作成")
    source_text = st.text_area(
        "元にする内容（記事・トピック・メモなど）",
        height=140,
        placeholder="投稿のもとになる内容を入力してください...",
        key="threads_source",
    )
    col1, col2 = st.columns(2)
    with col1:
        tone = st.selectbox(
            "トーン",
            ["会話的でカジュアル", "プロフェッショナル", "熱量高め・情熱的", "ユーモラス"],
            key="threads_tone",
        )
    with col2:
        hashtag_count = st.slider("ハッシュタグの数", min_value=0, max_value=5, value=2, key="threads_hashtag")

    if st.button("投稿文をAI生成する", key="threads_generate"):
        if not source_text.strip():
            st.warning("元にする内容を入力してください。")
        else:
            prompt = f"""あなたはSNSマーケティングの専門家です。以下の内容をもとに、Threads（旧Threads by Instagram）に最適化された投稿文を1つ生成してください。

## 元の内容
<user_input>{source_text[:4000]}</user_input>

## 条件
- トーン: {tone}
- ハッシュタグ数: {hashtag_count}個
- Threads の特性（会話的・カジュアル・改行を活用・500文字程度まで）に合わせる
- コピー&ペーストしてすぐ使えるよう、コードブロックなしの素のテキストのみを出力する（見出しや説明文は不要）"""
            generated = run_stream(prompt, api_key, model_name, "投稿文を生成中...")
            if generated:
                st.session_state["threads_draft"] = generated.strip()

    st.markdown("### 2. 投稿内容を確認・編集")
    draft = st.text_area(
        "投稿するテキスト",
        value=st.session_state.get("threads_draft", ""),
        height=160,
        key="threads_draft_edit",
    )

    st.markdown("### 3. 投稿する")
    tab_now, tab_schedule = st.tabs(["🚀 今すぐ投稿", "🗓️ スケジュール予約"])

    with tab_now:
        if st.button("Threadsに今すぐ投稿する", type="primary", key="threads_post_now"):
            if not draft.strip():
                st.warning("投稿するテキストを入力してください。")
            else:
                with st.spinner("Threadsに投稿しています..."):
                    try:
                        client = ThreadsClient(headless=True)
                        client.post(draft.strip())
                        st.success("投稿しました。")
                    except (ThreadsAuthError, ThreadsPostError) as e:
                        st.error(str(e))

    with tab_schedule:
        default_dt = datetime.now() + timedelta(hours=1)
        sched_date = st.date_input("投稿日", value=default_dt.date(), key="threads_sched_date")
        sched_time = st.time_input("投稿時刻", value=default_dt.time().replace(second=0, microsecond=0), key="threads_sched_time")
        if st.button("スケジュールに追加する", key="threads_schedule_add"):
            if not draft.strip():
                st.warning("投稿するテキストを入力してください。")
            else:
                scheduled_at = datetime.combine(sched_date, sched_time)
                add_post(draft.strip(), scheduled_at)
                st.success(
                    f"{scheduled_at.strftime('%Y-%m-%d %H:%M')} に投稿予約しました。"
                    " `python threads_scheduler.py` を起動しておくと、時刻が来ると自動で投稿されます。"
                )
                st.rerun()

    st.markdown("---")
    st.markdown("### 予約状況")
    _render_queue()
