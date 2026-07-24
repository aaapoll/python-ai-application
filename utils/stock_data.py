import re
import pandas as pd
import yfinance as yf

JP_CODE_RE = re.compile(r"^\d{4}[A-Z]?$")


def normalize_ticker(code: str) -> str:
    code = code.strip().upper()
    if JP_CODE_RE.match(code):
        return f"{code}.T"
    return code


def get_quote(code: str) -> dict:
    """現在値・配当利回り・PER・PBR などの基本情報を取得する。取得失敗時は error キーを含む。"""
    ticker = normalize_ticker(code)
    try:
        t = yf.Ticker(ticker)
        info = t.info
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
        if not price:
            return {"code": code, "ticker": ticker, "error": "価格を取得できませんでした"}
        return {
            "code": code,
            "ticker": ticker,
            "name": info.get("longName") or info.get("shortName") or code,
            "price": price,
            "previous_close": info.get("previousClose"),
            "dividend_yield": info.get("dividendYield"),
            "trailing_pe": info.get("trailingPE"),
            "price_to_book": info.get("priceToBook"),
            "market_cap": info.get("marketCap"),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
            "sector": info.get("sector"),
        }
    except Exception as e:
        return {"code": code, "ticker": ticker, "error": str(e)}


def get_history(code: str, period: str = "1y") -> pd.DataFrame:
    ticker = normalize_ticker(code)
    t = yf.Ticker(ticker)
    df = t.history(period=period)
    if df is None or df.empty:
        raise ValueError(f"{ticker} の価格履歴を取得できませんでした")
    return df


def compute_rsi(close: pd.Series, window: int = 14) -> float:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window).mean()
    avg_loss = loss.rolling(window).mean()
    last_gain = avg_gain.iloc[-1]
    last_loss = avg_loss.iloc[-1]
    if last_loss == 0:
        return 100.0
    rs = last_gain / last_loss
    return 100 - (100 / (1 + rs))


def compute_indicators(df: pd.DataFrame) -> dict:
    close = df["Close"].dropna()
    current_price = close.iloc[-1]
    prev_close = close.iloc[-2] if len(close) > 1 else current_price
    sma5 = close.rolling(5).mean().iloc[-1] if len(close) >= 5 else None
    sma25 = close.rolling(25).mean().iloc[-1] if len(close) >= 25 else None
    sma75 = close.rolling(75).mean().iloc[-1] if len(close) >= 75 else None
    rsi14 = compute_rsi(close, 14) if len(close) >= 15 else None
    high_52w = close.max()
    low_52w = close.min()

    return {
        "current_price": float(current_price),
        "change_pct": float((current_price - prev_close) / prev_close * 100) if prev_close else 0.0,
        "sma5": float(sma5) if sma5 is not None and not pd.isna(sma5) else None,
        "sma25": float(sma25) if sma25 is not None and not pd.isna(sma25) else None,
        "sma75": float(sma75) if sma75 is not None and not pd.isna(sma75) else None,
        "rsi14": float(rsi14) if rsi14 is not None and not pd.isna(rsi14) else None,
        "high_52w": float(high_52w),
        "low_52w": float(low_52w),
        "pct_from_high": float((current_price - high_52w) / high_52w * 100),
        "pct_from_low": float((current_price - low_52w) / low_52w * 100),
        "volume": int(df["Volume"].iloc[-1]) if "Volume" in df else None,
    }


def judge_signal(ind: dict) -> tuple[str, int, list[str]]:
    """テクニカル指標から簡易的な売買シグナルを判定する。(ラベル, スコア, 判定理由リスト) を返す。"""
    score = 0
    reasons = []

    price = ind["current_price"]
    sma25 = ind["sma25"]
    sma75 = ind["sma75"]
    rsi = ind["rsi14"]

    if sma25 is not None:
        if price > sma25:
            score += 1
            reasons.append("現在値が25日移動平均線を上回っており、短期的な上昇トレンド")
        else:
            score -= 1
            reasons.append("現在値が25日移動平均線を下回っており、短期的な下降トレンド")

    if sma25 is not None and sma75 is not None:
        if sma25 > sma75:
            score += 1
            reasons.append("25日線が75日線の上にあり、中期的にも上昇基調（ゴールデンクロス状態）")
        else:
            score -= 1
            reasons.append("25日線が75日線の下にあり、中期的には軟調（デッドクロス状態）")

    if rsi is not None:
        if rsi < 30:
            score += 1
            reasons.append(f"RSIが{rsi:.1f}と売られすぎ水準で、反発の余地")
        elif rsi > 70:
            score -= 1
            reasons.append(f"RSIが{rsi:.1f}と買われすぎ水準で、反落に注意")
        else:
            reasons.append(f"RSIは{rsi:.1f}で中立圏")

    if ind["pct_from_high"] > -3:
        reasons.append("52週高値圏に接近しており、高値掴みに注意")
    if ind["pct_from_low"] < 5:
        score += 1
        reasons.append("52週安値圏に近く、値ごろ感がある可能性")

    if score >= 2:
        label = "買い時の可能性"
    elif score <= -2:
        label = "売り時の可能性"
    else:
        label = "様子見・中立"

    return label, score, reasons
