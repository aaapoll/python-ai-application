from datetime import date, timedelta

import pandas as pd
import streamlit as st

from utils.ui_helpers import run_stream

COLUMNS = ["商品名", "商品URL", "価格", "カテゴリ", "メモ", "投稿予定日", "ステータス"]

SAMPLE_ROWS = [
    {
        "商品名": "〇〇 保湿クリーム 50g",
        "商品URL": "https://item.rakuten.co.jp/example-shop/0001/",
        "価格": "2980",
        "カテゴリ": "コスメ・美容",
        "メモ": "乾燥肌向け、香りが良い、旅行にも便利なサイズ",
        "投稿予定日": "",
        "ステータス": "未投稿",
    },
]


def _init_state():
    if "room_df" not in st.session_state:
        st.session_state["room_df"] = pd.DataFrame(SAMPLE_ROWS, columns=COLUMNS)


def render(api_key: str, model_name: str):
    st.caption(
        "紹介したい商品をCSVやリストで一括管理し、楽天ROOM投稿用のキャプション・ハッシュタグをAIで生成、"
        "投稿予定日のスケジュールも組める管理ツールです。"
    )
    st.info(
        "このツールは投稿文の作成と投稿スケジュールの管理を行うものです。楽天ROOMへの実際の投稿操作（ボタンのタップなど）は、"
        "自動化ツール・botの利用に関する規約リスクを避けるため、生成された内容をご自身でROOMアプリ／サイトに貼り付けて行ってください。",
        icon="ℹ️",
    )
    st.markdown("---")

    _init_state()

    with st.expander("📄 CSVから読み込む / サンプルをダウンロード", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            uploaded = st.file_uploader("CSVファイルを選択", type=["csv"], key="room_csv_upload")
            if uploaded is not None:
                try:
                    df = pd.read_csv(uploaded, dtype=str).fillna("")
                    for c in COLUMNS:
                        if c not in df.columns:
                            df[c] = ""
                    st.session_state["room_df"] = df[COLUMNS]
                    st.success(f"{len(df)}件の商品を読み込みました。")
                except Exception as e:
                    st.error(f"CSVの読み込みに失敗しました: {e}")
        with col2:
            sample_csv = pd.DataFrame(SAMPLE_ROWS, columns=COLUMNS).to_csv(index=False)
            st.download_button(
                "サンプルCSVをダウンロード",
                data=sample_csv.encode("utf-8-sig"),
                file_name="rakuten_room_sample.csv",
                mime="text/csv",
                key="room_sample_dl",
                use_container_width=True,
            )

    st.markdown("### 🛒 商品リスト")
    st.caption("表を直接編集できます。行の追加・削除も可能です。")
    edited_df = st.data_editor(
        st.session_state["room_df"],
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "商品URL": st.column_config.LinkColumn("商品URL"),
            "ステータス": st.column_config.SelectboxColumn("ステータス", options=["未投稿", "投稿済み"]),
        },
        key="room_data_editor",
    )
    st.session_state["room_df"] = edited_df

    st.markdown("---")
    st.markdown("### 📅 投稿スケジュールの自動割り振り")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        start_date = st.date_input("投稿開始日", value=date.today(), key="room_start_date")
    with col2:
        interval = st.number_input("投稿間隔（日）", min_value=1, max_value=14, value=1, key="room_interval")
    with col3:
        st.write("")
        st.write("")
        assign_clicked = st.button("投稿予定日が未設定の行に割り振る", use_container_width=True, key="room_assign_schedule")

    if assign_clicked:
        df = st.session_state["room_df"].copy()
        current = start_date
        for idx, row in df.iterrows():
            if not str(row.get("商品名", "")).strip():
                continue
            has_date = str(row.get("投稿予定日", "")).strip() not in ("", "nan", "NaT")
            if not has_date:
                df.at[idx, "投稿予定日"] = current.isoformat()
                current += timedelta(days=int(interval))
        st.session_state["room_df"] = df
        st.rerun()

    st.markdown("---")
    st.markdown("### ✍️ 投稿文の生成設定")
    col1, col2, col3 = st.columns(3)
    with col1:
        tone = st.selectbox(
            "トーン",
            ["親しみやすい・カジュアル", "丁寧・上品", "テンション高め・熱量重視", "シンプル・簡潔"],
            key="room_tone",
        )
    with col2:
        persona = st.text_input("一人称・キャラ設定（任意）", placeholder="例：わたし／2児の母／コスメ好きOL", key="room_persona")
    with col3:
        hashtag_count = st.slider("ハッシュタグ数", min_value=0, max_value=10, value=5, key="room_hashtag_count")

    generate_clicked = st.button(
        "商品リストの投稿文をまとめて生成する", type="primary", use_container_width=True, key="room_generate"
    )

    if generate_clicked:
        df = st.session_state["room_df"]
        target_rows = [row for _, row in df.iterrows() if str(row.get("商品名", "")).strip()]
        if not target_rows:
            st.warning("商品名が入力された行がありません。商品リストに1件以上入力してください。")
        else:
            items_text = "\n".join(
                f"{i + 1}. 商品名: {r.get('商品名', '')} / URL: {r.get('商品URL', '')} / 価格: {r.get('価格', '')} / "
                f"カテゴリ: {r.get('カテゴリ', '')} / メモ: {r.get('メモ', '')}"
                for i, r in enumerate(target_rows)
            )
            persona_line = f"- 投稿者のキャラ設定: {persona}\n" if persona.strip() else ""

            prompt = f"""あなたは楽天ROOMで商品を紹介する人気インフルエンサーです。以下の商品リストをもとに、
商品ごとに楽天ROOM投稿用のキャプションを作成してください。

## 投稿条件
- トーン: {tone}
{persona_line}- ハッシュタグ数: 各投稿につき{hashtag_count}個
- 実際に使った・気になっているという個人の体験談風の語り口にする
- 効果・効能を断定するような誇大表現、ステルスマーケティングと誤解されうる表現は避ける
- 商品ごとに「見出し（1行）」「紹介文（3〜5行）」「ハッシュタグ」の3パート構成で出力する

## 商品リスト
<user_input>
{items_text}
</user_input>

## 出力形式
商品ごとに「### {{番号}}. {{商品名}}」の見出しを付け、その下に見出しコピー・紹介文・ハッシュタグを出力してください。
コピー&ペーストしてすぐ使えるよう、コードブロックは使わず素のテキストで出力してください。"""

            st.markdown("---")
            st.markdown("### 生成された投稿文")
            run_stream(prompt, api_key, model_name, "投稿文を生成中...")

    st.markdown("---")
    csv_data = st.session_state["room_df"].to_csv(index=False)
    st.download_button(
        "商品リスト・スケジュールをCSVでダウンロード",
        data=csv_data.encode("utf-8-sig"),
        file_name="rakuten_room_list.csv",
        mime="text/csv",
        key="room_export",
        use_container_width=True,
    )
