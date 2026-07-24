import streamlit as st
from utils.stock_data import get_history, compute_indicators, judge_signal, normalize_ticker
from utils.gemini_client import generate

SIGNAL_STYLE = {
    "買い時の可能性": ("🟢", "success"),
    "売り時の可能性": ("🔴", "error"),
    "様子見・中立": ("🟡", "warning"),
}


def render(api_key: str, model_name: str):
    st.caption("移動平均線・RSIなど実際の値動きデータをもとに、買い時・売り時の目安をテクニカル分析で判定します。")
    st.info(
        "本ツールは過去の価格データに基づく簡易的なテクニカル分析であり、将来の値動きを保証するものではありません。"
        "投資助言ではなく、投資判断は自己責任で行ってください。",
        icon="⚠️",
    )
    st.markdown("---")

    col1, col2 = st.columns([2, 1])
    with col1:
        code = st.text_input("銘柄コード（例: 7203、6758、AAPL）", placeholder="7203", key="judge_code")
    with col2:
        ai_explain = st.checkbox("AIによる解説を生成する", value=True, key="judge_ai")

    if st.button("判定する", type="primary", use_container_width=True, key="judge_submit"):
        if not code.strip():
            st.warning("銘柄コードを入力してください。")
            return

        with st.spinner("価格データを取得中..."):
            try:
                df = get_history(code, period="1y")
                ind = compute_indicators(df)
            except Exception as e:
                st.error(f"データ取得に失敗しました: {e}")
                return

        label, score, reasons = judge_signal(ind)
        emoji, alert_type = SIGNAL_STYLE[label]

        st.markdown(f"### {normalize_ticker(code)} の判定結果")
        getattr(st, alert_type)(f"{emoji} **{label}**（判定スコア: {score:+d}）")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("現在値", f"{ind['current_price']:,.1f}", f"{ind['change_pct']:+.2f}%")
        c2.metric("RSI(14)", f"{ind['rsi14']:.1f}" if ind["rsi14"] is not None else "-")
        c3.metric("52週高値からの乖離", f"{ind['pct_from_high']:+.1f}%")
        c4.metric("52週安値からの乖離", f"{ind['pct_from_low']:+.1f}%")

        c5, c6, c7 = st.columns(3)
        c5.metric("SMA5", f"{ind['sma5']:,.1f}" if ind["sma5"] else "-")
        c6.metric("SMA25", f"{ind['sma25']:,.1f}" if ind["sma25"] else "-")
        c7.metric("SMA75", f"{ind['sma75']:,.1f}" if ind["sma75"] else "-")

        st.markdown("#### 判定根拠")
        for r in reasons:
            st.markdown(f"- {r}")

        chart_df = df[["Close"]].copy()
        chart_df["SMA25"] = df["Close"].rolling(25).mean()
        chart_df["SMA75"] = df["Close"].rolling(75).mean()
        st.markdown("#### 株価推移（直近1年）")
        st.line_chart(chart_df)

        if ai_explain:
            prompt = f"""以下はある銘柄のテクニカル指標です。この数値をもとに、なぜ「{label}」という判定になったのかを
初心者にもわかりやすく300字程度で解説してください。断定的な投資推奨表現は避け、あくまで参考情報である旨を明記してください。

<user_input>
現在値: {ind['current_price']:.1f}（前日比 {ind['change_pct']:+.2f}%）
SMA5: {ind['sma5']}
SMA25: {ind['sma25']}
SMA75: {ind['sma75']}
RSI(14): {ind['rsi14']}
52週高値からの乖離: {ind['pct_from_high']:+.1f}%
52週安値からの乖離: {ind['pct_from_low']:+.1f}%
判定: {label}（スコア {score:+d}）
判定根拠: {"; ".join(reasons)}
</user_input>"""
            st.markdown("#### AIによる解説")
            with st.spinner("解説を生成中..."):
                try:
                    st.markdown(generate(prompt, api_key=api_key, model_name=model_name))
                except Exception as e:
                    st.error(f"解説生成に失敗しました: {e}")
