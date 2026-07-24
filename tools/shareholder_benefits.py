import streamlit as st
from utils.stock_data import get_quote
from utils.gemini_client import generate

# 優待内容・必要株数は変更されることがあるため、最終確認は各社IR情報で行うこと前提の参考データ。
BENEFITS = [
    {"code": "2811", "name": "カゴメ", "category": "食品・飲料", "min_shares": 100, "detail": "自社製品（トマトジュース等）の詰め合わせ"},
    {"code": "2502", "name": "アサヒグループホールディングス", "category": "食品・飲料", "min_shares": 100, "detail": "自社グループ商品の詰め合わせ"},
    {"code": "2914", "name": "日本たばこ産業（JT）", "category": "食品・飲料", "min_shares": 100, "detail": "自社グループ食品・飲料のカタログギフト"},
    {"code": "3197", "name": "すかいらーくホールディングス", "category": "グルメ・外食", "min_shares": 100, "detail": "グループ店舗で使える食事優待カード"},
    {"code": "9861", "name": "吉野家ホールディングス", "category": "グルメ・外食", "min_shares": 100, "detail": "グループ店舗で使える食事券"},
    {"code": "7581", "name": "サイゼリヤ", "category": "グルメ・外食", "min_shares": 100, "detail": "店舗で使える優待クーポン"},
    {"code": "3395", "name": "サンマルクホールディングス", "category": "グルメ・外食", "min_shares": 100, "detail": "グループ店舗で使える食事券"},
    {"code": "3563", "name": "FOOD & LIFE COMPANIES（スシロー）", "category": "グルメ・外食", "min_shares": 100, "detail": "スシロー等で使えるポイント優待"},
    {"code": "7550", "name": "ゼンショーホールディングス", "category": "グルメ・外食", "min_shares": 100, "detail": "すき家・なか卯等で使える食事券"},
    {"code": "3382", "name": "セブン＆アイ・ホールディングス", "category": "小売・買物券", "min_shares": 100, "detail": "グループ店舗で使える買物優待券"},
    {"code": "8267", "name": "イオン", "category": "小売・買物券", "min_shares": 100, "detail": "「オーナーズカード」による買物代金キャッシュバック"},
    {"code": "3050", "name": "DCMホールディングス", "category": "小売・買物券", "min_shares": 100, "detail": "ホームセンターで使える買物優待券"},
    {"code": "3038", "name": "神戸物産（業務スーパー）", "category": "小売・買物券", "min_shares": 100, "detail": "業務スーパー等で使える優待券"},
    {"code": "3048", "name": "ビックカメラ", "category": "小売・買物券", "min_shares": 100, "detail": "店舗で使える買物優待券"},
    {"code": "9831", "name": "ヤマダホールディングス", "category": "小売・買物券", "min_shares": 100, "detail": "店舗で使える買物優待券"},
    {"code": "7532", "name": "パン・パシフィック・インターナショナルHD（ドン・キホーテ）", "category": "小売・買物券", "min_shares": 100, "detail": "グループ店舗で使える買物優待券"},
    {"code": "9202", "name": "ANAホールディングス", "category": "旅行・交通", "min_shares": 100, "detail": "国内線片道1区間の株主優待割引券"},
    {"code": "9201", "name": "日本航空（JAL）", "category": "旅行・交通", "min_shares": 100, "detail": "国内線片道1区間の株主優待割引券"},
    {"code": "9603", "name": "エイチ・アイ・エス（HIS）", "category": "旅行・交通", "min_shares": 100, "detail": "旅行代金割引券"},
    {"code": "4661", "name": "オリエンタルランド", "category": "レジャー・エンタメ", "min_shares": 100, "detail": "東京ディズニーリゾート1デーパスポート等（保有株数・期間で変動）"},
    {"code": "8136", "name": "サンリオ", "category": "レジャー・エンタメ", "min_shares": 100, "detail": "サンリオピューロランド割引・グッズ割引券"},
    {"code": "9601", "name": "松竹", "category": "レジャー・エンタメ", "min_shares": 100, "detail": "映画・演劇の株主優待鑑賞券"},
    {"code": "8591", "name": "オリックス", "category": "金融・カタログギフト", "min_shares": 100, "detail": "カタログギフト（隔年）"},
    {"code": "9433", "name": "KDDI", "category": "通信・カタログギフト", "min_shares": 100, "detail": "全国各地の特産品カタログギフト（保有期間で内容変動）"},
    {"code": "4452", "name": "花王", "category": "生活用品・美容", "min_shares": 100, "detail": "自社製品の詰め合わせ"},
    {"code": "8113", "name": "ユニ・チャーム", "category": "生活用品・美容", "min_shares": 100, "detail": "自社製品の詰め合わせ"},
    {"code": "3543", "name": "コメダホールディングス", "category": "グルメ・外食", "min_shares": 100, "detail": "コメダ珈琲店で使える飲食優待券"},
]

CATEGORIES = sorted({b["category"] for b in BENEFITS})


def render(api_key: str, model_name: str):
    st.caption("株主優待が魅力的な銘柄を、カテゴリや予算から絞り込んで探せます。最低投資金額はリアルタイムの株価から概算します。")
    st.info(
        "優待内容・必要株数は変更される場合があります。投資判断の前に必ず各社の公式IR情報をご確認ください。"
        "本ツールは情報提供のみを目的とし、投資助言ではありません。",
        icon="⚠️",
    )
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        categories = st.multiselect("優待カテゴリ", CATEGORIES, default=[], key="benefit_categories")
    with col2:
        budget_man = st.slider("予算（最低投資金額の上限・万円）", min_value=1, max_value=200, value=50, key="benefit_budget")

    fetch_price = st.checkbox("最新株価から最低投資金額・配当利回りを取得する（通信が発生します）", value=True, key="benefit_fetch")
    ai_comment = st.checkbox("AIによる総括コメントを生成する", value=False, key="benefit_ai_comment")

    if st.button("優待銘柄を検索する", type="primary", use_container_width=True, key="benefit_search"):
        candidates = [b for b in BENEFITS if not categories or b["category"] in categories]
        if not candidates:
            st.warning("条件に合う銘柄が見つかりませんでした。カテゴリの選択を見直してください。")
            return

        rows = []
        failed = []
        progress = st.progress(0.0) if fetch_price else None
        for i, b in enumerate(candidates):
            row = dict(b)
            if fetch_price:
                q = get_quote(b["code"])
                if "error" in q:
                    failed.append(f"{b['code']} {b['name']}")
                    row["price"] = None
                    row["min_investment"] = None
                    row["dividend_yield"] = None
                else:
                    row["price"] = q["price"]
                    row["min_investment"] = q["price"] * b["min_shares"]
                    row["dividend_yield"] = q.get("dividend_yield")
                progress.progress((i + 1) / len(candidates))
            rows.append(row)
        if progress:
            progress.empty()

        if fetch_price:
            budget_yen = budget_man * 10000
            rows = [r for r in rows if r["min_investment"] is None or r["min_investment"] <= budget_yen]
            rows.sort(key=lambda r: (r["min_investment"] is None, r["min_investment"] or 0))

        if not rows:
            st.warning("予算内で条件に合う銘柄が見つかりませんでした。予算を上げるか、カテゴリを広げてください。")
            return

        st.markdown(f"### 検索結果（{len(rows)}件）")
        for r in rows:
            with st.container(border=True):
                c1, c2 = st.columns([3, 2])
                with c1:
                    st.markdown(f"**{r['code']} {r['name']}**　`{r['category']}`")
                    st.caption(f"優待内容: {r['detail']}（{r['min_shares']}株以上保有が目安）")
                with c2:
                    if fetch_price and r.get("price"):
                        st.metric("最低投資金額（概算）", f"{r['min_investment']:,.0f} 円")
                        if r.get("dividend_yield"):
                            st.caption(f"配当利回り: 約{r['dividend_yield'] * 100:.2f}%")
                    elif fetch_price:
                        st.caption("株価取得失敗")

        if failed:
            st.caption(f"以下の銘柄は株価を取得できませんでした: {', '.join(failed)}")

        if ai_comment:
            summary_lines = "\n".join(
                f"- {r['code']} {r['name']}（{r['category']}）: {r['detail']}"
                + (f" / 最低投資金額 約{r['min_investment']:,.0f}円" if r.get("min_investment") else "")
                for r in rows[:15]
            )
            prompt = f"""以下は株主優待が魅力的な候補銘柄の一覧です。初心者にもわかりやすく、それぞれの魅力や選び方のポイントを300〜400字程度でまとめてください。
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
