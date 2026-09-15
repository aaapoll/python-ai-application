import streamlit as st
from utils.stock_data import get_quote
from utils.gemini_client import generate

# 高配当が期待されやすい主要銘柄のプリセット候補（配当利回りは常時変動するためリアルタイム取得する）
PRESET_UNIVERSE = [
    ("8306", "三菱UFJフィナンシャル・グループ"), ("8316", "三井住友フィナンシャルグループ"),
    ("8411", "みずほフィナンシャルグループ"), ("8766", "東京海上ホールディングス"),
    ("8058", "三菱商事"), ("8031", "三井物産"), ("8001", "伊藤忠商事"), ("8053", "住友商事"),
    ("2914", "日本たばこ産業（JT）"), ("9433", "KDDI"), ("9432", "日本電信電話（NTT）"),
    ("9434", "ソフトバンク"), ("5108", "ブリヂストン"), ("7203", "トヨタ自動車"),
    ("8591", "オリックス"), ("8801", "三井不動産"), ("8802", "三菱地所"),
    ("1605", "INPEX"), ("5020", "ENEOSホールディングス"), ("9101", "日本郵船"),
    ("9104", "商船三井"), ("9107", "川崎汽船"), ("4502", "武田薬品工業"),
    ("2502", "アサヒグループホールディングス"), ("7267", "本田技研工業"),
    ("6301", "コマツ"), ("5401", "日本製鉄"), ("8628", "松井証券"),
    ("7182", "ゆうちょ銀行"), ("8309", "三井住友トラスト・ホールディングス"),
]


def render(api_key: str, model_name: str):
    st.caption("配当利回り・PERなどの条件で高配当銘柄を検索します。株価・配当データはリアルタイムに取得します。")
    st.info("表示される情報は参考値であり、投資助言ではありません。最終判断は各社IR・証券会社の情報でご確認ください。", icon="⚠️")
    st.markdown("---")

    source = st.radio("検索対象", ["主要銘柄プリセットから検索", "銘柄コードを指定して検索"], horizontal=True, key="div_source")

    if source == "銘柄コードを指定して検索":
        codes_input = st.text_area(
            "銘柄コード（カンマ・改行区切り、例: 7203, 6758, 9432）",
            placeholder="7203, 6758, 9432",
            key="div_codes",
        )
    else:
        st.caption(f"銀行・商社・通信など高配当になりやすい主要{len(PRESET_UNIVERSE)}銘柄が対象です。")

    col1, col2, col3 = st.columns(3)
    with col1:
        min_yield = st.slider("最低配当利回り（%）", min_value=0.0, max_value=8.0, value=3.0, step=0.1, key="div_min_yield")
    with col2:
        max_per = st.number_input("PER上限（0=指定なし）", min_value=0.0, value=0.0, step=1.0, key="div_max_per")
    with col3:
        sort_key = st.selectbox("並び替え", ["配当利回りが高い順", "PERが低い順", "時価総額が大きい順"], key="div_sort")

    ai_comment = st.checkbox("AIによる総括コメントを生成する", value=False, key="div_ai_comment")

    if st.button("検索する", type="primary", use_container_width=True, key="div_search"):
        if source == "銘柄コードを指定して検索":
            raw = codes_input.replace("\n", ",").replace("、", ",")
            codes = [c.strip() for c in raw.split(",") if c.strip()]
            if not codes:
                st.warning("銘柄コードを入力してください。")
                return
            candidates = [(c, "") for c in codes]
        else:
            candidates = PRESET_UNIVERSE

        results = []
        failed = []
        progress = st.progress(0.0)
        for i, (code, name_hint) in enumerate(candidates):
            q = get_quote(code)
            progress.progress((i + 1) / len(candidates))
            if "error" in q or not q.get("dividend_yield"):
                failed.append(f"{code} {name_hint}".strip())
                continue
            results.append(q)
        progress.empty()

        results = [r for r in results if r["dividend_yield"] * 100 >= min_yield]
        if max_per > 0:
            results = [r for r in results if r.get("trailing_pe") and r["trailing_pe"] <= max_per]

        if sort_key == "配当利回りが高い順":
            results.sort(key=lambda r: r["dividend_yield"], reverse=True)
        elif sort_key == "PERが低い順":
            results.sort(key=lambda r: r.get("trailing_pe") or float("inf"))
        else:
            results.sort(key=lambda r: r.get("market_cap") or 0, reverse=True)

        if not results:
            st.warning("条件に合う銘柄が見つかりませんでした。条件を緩めて再検索してください。")
            if failed:
                st.caption(f"取得できなかった銘柄: {', '.join(failed)}")
            return

        st.markdown(f"### 検索結果（{len(results)}件）")
        table = [
            {
                "コード": r["code"],
                "銘柄名": r["name"],
                "株価": f"{r['price']:,.0f}円",
                "配当利回り": f"{r['dividend_yield'] * 100:.2f}%",
                "PER": f"{r['trailing_pe']:.1f}" if r.get("trailing_pe") else "-",
                "PBR": f"{r['price_to_book']:.2f}" if r.get("price_to_book") else "-",
                "時価総額": f"{r['market_cap'] / 1e8:,.0f}億円" if r.get("market_cap") else "-",
            }
            for r in results
        ]
        st.dataframe(table, use_container_width=True, hide_index=True)

        if failed:
            st.caption(f"データを取得できなかった銘柄: {', '.join(failed)}")

        if ai_comment:
            summary_lines = "\n".join(
                f"- {r['code']} {r['name']}: 配当利回り{r['dividend_yield']*100:.2f}%, PER{r.get('trailing_pe') or '-'}"
                for r in results[:15]
            )
            prompt = f"""以下は配当利回り条件で抽出した高配当銘柄の一覧です。それぞれの特徴と、高配当株投資で一般的に注意すべきポイント（減配リスク・株価変動リスクなど）を300〜400字程度でまとめてください。
特定銘柄の購入を断定的に推奨せず、あくまで参考情報である旨を明記してください。

<user_input>
{summary_lines}
</user_input>"""
            st.markdown("### AIによる総括コメント")
            with st.spinner("コメントを生成中..."):
                try:
                    st.markdown(generate(prompt, api_key=api_key, model_name=model_name))
                except Exception as e:
                    st.error(f"コメント生成に失敗しました: {e}")
