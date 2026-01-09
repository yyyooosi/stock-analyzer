"""API routes for stock analyzer."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.schemas.stock import (
    ScreeningCriteria,
    ScreeningResponse,
    ScreeningResultItem,
    StockDetailResponse,
    StockResponse,
    DashboardResponse,
    TopStockItem,
    MarketOverview,
    FinancialDataResponse,
    TechnicalDataResponse,
    StockScoreResponse,
)
from app.services.financial_api import get_financial_client, MockFinancialClient
from app.services.screener import ScreenerService, PRESET_CRITERIA
from app.scoring.engine import ScoringEngine

router = APIRouter()


# ========== Dashboard ==========

@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard():
    """
    ダッシュボード情報を取得。

    - 市場概況
    - 本日の注目銘柄TOP10
    - 戦略別おすすめ銘柄
    """
    client = get_financial_client()
    scoring_engine = ScoringEngine()
    screener = ScreenerService()

    try:
        # サンプル銘柄のデータを取得してスコアリング
        sample_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "JNJ", "JPM", "V", "PG", "KO"]
        stocks_with_scores = []

        for ticker in sample_tickers:
            profile = await client.get_stock_profile(ticker)
            quote = await client.get_quote(ticker)
            metrics = await client.get_key_metrics(ticker)

            if profile and quote:
                # スコア計算
                financials = {
                    "ticker": ticker,
                    "key_metrics": metrics[0] if metrics else {},
                }
                technicals = {
                    "sma_50": quote.get("price", 0) * 0.95,
                    "sma_200": quote.get("price", 0) * 0.90,
                    "rsi_14": 55,
                    "macd": 1.5,
                    "macd_signal": 1.0,
                }

                score_result = scoring_engine.calculate_score(
                    financials, technicals, quote
                )

                stock_data = {
                    "ticker": ticker,
                    "name": profile.get("name"),
                    "sector": profile.get("sector"),
                    "price": quote.get("price"),
                    "market_cap": profile.get("market_cap"),
                    "pe_ratio": quote.get("pe_ratio"),
                    "peg_ratio": metrics[0].get("peg_ratio") if metrics else None,
                    "roe": metrics[0].get("roe") if metrics else None,
                    "eps_growth": metrics[0].get("eps_growth") if metrics else None,
                    "dividend_yield": metrics[0].get("dividend_yield") if metrics else None,
                    "total_score": score_result.total_score,
                    "growth_score": score_result.growth_score,
                    "value_score": score_result.value_score,
                    "quality_score": score_result.quality_score,
                    "dividend_score": score_result.dividend_score,
                    "technical_score": score_result.technical_score,
                    "primary_strengths": score_result.primary_strengths,
                }
                stocks_with_scores.append(stock_data)

        # 総合スコア順でソート
        stocks_with_scores.sort(key=lambda x: x["total_score"], reverse=True)

        # TOP10銘柄
        top_stocks = [
            TopStockItem(
                ticker=s["ticker"],
                name=s["name"],
                sector=s["sector"],
                price=Decimal(str(s["price"])) if s["price"] else None,
                total_score=Decimal(str(s["total_score"])),
                primary_reason=", ".join(s["primary_strengths"]) if s["primary_strengths"] else "バランス良好",
            )
            for s in stocks_with_scores[:10]
        ]

        # 戦略別銘柄を抽出
        growth_stocks = screener.filter_stocks(stocks_with_scores, PRESET_CRITERIA["growth"])[:5]
        value_stocks = screener.filter_stocks(stocks_with_scores, PRESET_CRITERIA["value"])[:5]
        dividend_stocks = screener.filter_stocks(stocks_with_scores, PRESET_CRITERIA["dividend"])[:5]

        return DashboardResponse(
            market_overview=MarketOverview(
                sp500_price=Decimal("4890.50"),
                sp500_change=Decimal("0.85"),
                nasdaq_price=Decimal("15420.30"),
                nasdaq_change=Decimal("1.12"),
                updated_at=datetime.utcnow(),
            ),
            top_stocks=top_stocks,
            growth_stocks=growth_stocks,
            value_stocks=value_stocks,
            dividend_stocks=dividend_stocks,
        )
    finally:
        await client.close()


# ========== Screening ==========

@router.post("/screener", response_model=ScreeningResponse)
async def screen_stocks(criteria: ScreeningCriteria):
    """
    条件に基づいて銘柄をスクリーニング。

    ファンダメンタル・テクニカル・配当など多様な条件を指定可能。
    """
    client = get_financial_client()
    scoring_engine = ScoringEngine()
    screener = ScreenerService()

    try:
        # 全銘柄を取得（実際のAPIの場合はページネーション実装）
        all_stocks = await client.get_stock_screener(
            market_cap_min=criteria.market_cap_min * 1_000_000_000 if criteria.market_cap_min else None,
            market_cap_max=criteria.market_cap_max * 1_000_000_000 if criteria.market_cap_max else None,
            sector=criteria.sectors[0] if criteria.sectors else None,
        )

        stocks_with_data = []

        for stock_info in all_stocks:
            ticker = stock_info.get("symbol")
            quote = await client.get_quote(ticker)
            metrics = await client.get_key_metrics(ticker)

            if quote:
                financials = {
                    "ticker": ticker,
                    "key_metrics": metrics[0] if metrics else {},
                }
                technicals = {
                    "sma_50": quote.get("price", 0) * 0.95,
                    "sma_200": quote.get("price", 0) * 0.90,
                    "rsi_14": 55,
                    "macd": 1.5,
                    "macd_signal": 1.0,
                }

                score_result = scoring_engine.calculate_score(
                    financials, technicals, quote
                )

                stock_data = {
                    "ticker": ticker,
                    "name": stock_info.get("companyName"),
                    "sector": stock_info.get("sector"),
                    "price": quote.get("price"),
                    "market_cap": stock_info.get("marketCap"),
                    "pe_ratio": quote.get("pe_ratio"),
                    "peg_ratio": metrics[0].get("peg_ratio") if metrics else None,
                    "roe": metrics[0].get("roe") if metrics else None,
                    "eps_growth": metrics[0].get("eps_growth") if metrics else None,
                    "revenue_growth": metrics[0].get("revenue_growth") if metrics else None,
                    "operating_margin": metrics[0].get("operating_margin") if metrics else None,
                    "dividend_yield": metrics[0].get("dividend_yield") if metrics else None,
                    "payout_ratio": metrics[0].get("payout_ratio") if metrics else None,
                    "current_ratio": metrics[0].get("current_ratio") if metrics else None,
                    "debt_to_equity": metrics[0].get("debt_to_equity") if metrics else None,
                    "sma_50": technicals["sma_50"],
                    "sma_200": technicals["sma_200"],
                    "rsi_14": technicals["rsi_14"],
                    "macd": technicals["macd"],
                    "macd_signal": technicals["macd_signal"],
                    "total_score": score_result.total_score,
                    "growth_score": score_result.growth_score,
                    "value_score": score_result.value_score,
                    "quality_score": score_result.quality_score,
                    "dividend_score": score_result.dividend_score,
                    "technical_score": score_result.technical_score,
                }
                stocks_with_data.append(stock_data)

        # フィルタリング
        results = screener.filter_stocks(stocks_with_data, criteria)

        return ScreeningResponse(
            total_count=len(results),
            results=results,
            criteria_used=criteria,
        )
    finally:
        await client.close()


@router.get("/screener/presets/{preset_name}", response_model=ScreeningResponse)
async def screen_with_preset(preset_name: str):
    """
    プリセット条件でスクリーニング。

    利用可能なプリセット:
    - growth: 成長株
    - value: 割安株
    - dividend: 高配当株
    - quality: 財務健全株
    """
    if preset_name not in PRESET_CRITERIA:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown preset: {preset_name}. Available: {list(PRESET_CRITERIA.keys())}",
        )

    return await screen_stocks(PRESET_CRITERIA[preset_name])


# ========== Stock Detail ==========

@router.get("/stocks/{ticker}", response_model=StockDetailResponse)
async def get_stock_detail(ticker: str):
    """
    銘柄の詳細情報を取得。

    - 企業概要
    - 最新株価
    - 財務データ
    - スコア
    """
    client = get_financial_client()
    scoring_engine = ScoringEngine()

    try:
        profile = await client.get_stock_profile(ticker.upper())
        if not profile:
            raise HTTPException(status_code=404, detail=f"Stock not found: {ticker}")

        quote = await client.get_quote(ticker.upper())
        metrics = await client.get_key_metrics(ticker.upper())

        # スコア計算
        financials = {
            "ticker": ticker.upper(),
            "key_metrics": metrics[0] if metrics else {},
        }
        technicals = {
            "sma_50": quote.get("price", 0) * 0.95 if quote else 0,
            "sma_200": quote.get("price", 0) * 0.90 if quote else 0,
            "rsi_14": 55,
            "macd": 1.5,
            "macd_signal": 1.0,
        }

        score_result = scoring_engine.calculate_score(
            financials, technicals, quote or {}
        )

        # レスポンス構築
        stock_response = StockResponse(
            id=1,
            ticker=profile["ticker"],
            name=profile["name"],
            sector=profile.get("sector"),
            industry=profile.get("industry"),
            market_cap=Decimal(str(profile.get("market_cap", 0))) if profile.get("market_cap") else None,
            exchange=profile.get("exchange"),
            country=profile.get("country", "US"),
            description=profile.get("description"),
            logo_url=profile.get("logo_url"),
            website=profile.get("website"),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        latest_financials = None
        if metrics:
            m = metrics[0]
            latest_financials = FinancialDataResponse(
                id=1,
                period_type="annual",
                period_date=date.today(),
                fiscal_year=2024,
                pe_ratio=Decimal(str(m.get("pe_ratio", 0))) if m.get("pe_ratio") else None,
                pb_ratio=Decimal(str(m.get("pb_ratio", 0))) if m.get("pb_ratio") else None,
                peg_ratio=Decimal(str(m.get("peg_ratio", 0))) if m.get("peg_ratio") else None,
                roe=Decimal(str(m.get("roe", 0))) if m.get("roe") else None,
                roa=Decimal(str(m.get("roa", 0))) if m.get("roa") else None,
                current_ratio=Decimal(str(m.get("current_ratio", 0))) if m.get("current_ratio") else None,
                debt_to_equity=Decimal(str(m.get("debt_to_equity", 0))) if m.get("debt_to_equity") else None,
                dividend_yield=Decimal(str(m.get("dividend_yield", 0))) if m.get("dividend_yield") else None,
                payout_ratio=Decimal(str(m.get("payout_ratio", 0))) if m.get("payout_ratio") else None,
            )

        latest_score = StockScoreResponse(
            id=1,
            date=date.today(),
            growth_score=Decimal(str(score_result.growth_score)),
            value_score=Decimal(str(score_result.value_score)),
            quality_score=Decimal(str(score_result.quality_score)),
            dividend_score=Decimal(str(score_result.dividend_score)),
            technical_score=Decimal(str(score_result.technical_score)),
            total_score=Decimal(str(score_result.total_score)),
        )

        return StockDetailResponse(
            stock=stock_response,
            latest_price=Decimal(str(quote.get("price", 0))) if quote and quote.get("price") else None,
            price_change_1d=Decimal(str(quote.get("change_percent", 0))) if quote and quote.get("change_percent") else None,
            latest_financials=latest_financials,
            latest_score=latest_score,
        )
    finally:
        await client.close()


@router.get("/stocks/{ticker}/history")
async def get_stock_history(
    ticker: str,
    period: str = Query("1y", description="期間: 1m, 3m, 6m, 1y, 5y"),
):
    """
    銘柄の株価履歴を取得。
    """
    client = get_financial_client()

    try:
        # 期間の計算
        end_date = date.today()
        period_days = {
            "1m": 30,
            "3m": 90,
            "6m": 180,
            "1y": 365,
            "5y": 1825,
        }
        days = period_days.get(period, 365)
        start_date = end_date - timedelta(days=days)

        prices = await client.get_historical_prices(
            ticker.upper(), start_date, end_date
        )

        return {
            "ticker": ticker.upper(),
            "period": period,
            "data": prices,
        }
    finally:
        await client.close()


# ========== Sectors ==========

@router.get("/sectors")
async def get_sectors():
    """
    利用可能なセクター一覧を取得。
    """
    return {
        "sectors": [
            "Technology",
            "Healthcare",
            "Financial Services",
            "Consumer Cyclical",
            "Consumer Defensive",
            "Industrials",
            "Energy",
            "Utilities",
            "Real Estate",
            "Basic Materials",
            "Communication Services",
        ]
    }


# ========== Health Check ==========

@router.get("/health")
async def health_check():
    """ヘルスチェック."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}
