"""Pydantic schemas for stock data."""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field


# ========== Stock Schemas ==========

class StockBase(BaseModel):
    """Base stock schema."""

    ticker: str
    name: str
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[Decimal] = None
    exchange: Optional[str] = None


class StockCreate(StockBase):
    """Schema for creating a stock."""

    pass


class StockResponse(StockBase):
    """Schema for stock response."""

    id: int
    country: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    website: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ========== Financial Data Schemas ==========

class FinancialDataResponse(BaseModel):
    """Schema for financial data response."""

    id: int
    period_type: str
    period_date: date
    fiscal_year: int
    fiscal_quarter: Optional[int] = None

    # 収益性指標
    revenue: Optional[Decimal] = None
    gross_profit: Optional[Decimal] = None
    operating_income: Optional[Decimal] = None
    net_income: Optional[Decimal] = None
    eps: Optional[Decimal] = None
    eps_diluted: Optional[Decimal] = None

    # マージン
    gross_margin: Optional[Decimal] = None
    operating_margin: Optional[Decimal] = None
    net_margin: Optional[Decimal] = None

    # バリュエーション
    pe_ratio: Optional[Decimal] = None
    pb_ratio: Optional[Decimal] = None
    peg_ratio: Optional[Decimal] = None

    # 効率性
    roe: Optional[Decimal] = None
    roa: Optional[Decimal] = None

    # 財務健全性
    current_ratio: Optional[Decimal] = None
    debt_to_equity: Optional[Decimal] = None
    equity_ratio: Optional[Decimal] = None

    # 配当
    dividend_yield: Optional[Decimal] = None
    payout_ratio: Optional[Decimal] = None

    class Config:
        from_attributes = True


# ========== Technical Data Schemas ==========

class TechnicalDataResponse(BaseModel):
    """Schema for technical data response."""

    id: int
    date: date
    open: Optional[Decimal] = None
    high: Optional[Decimal] = None
    low: Optional[Decimal] = None
    close: Optional[Decimal] = None
    volume: Optional[int] = None

    # 移動平均
    sma_50: Optional[Decimal] = None
    sma_200: Optional[Decimal] = None

    # テクニカル指標
    rsi_14: Optional[Decimal] = None
    macd: Optional[Decimal] = None
    macd_signal: Optional[Decimal] = None

    # 変化率
    price_change_1d: Optional[Decimal] = None
    price_change_1w: Optional[Decimal] = None
    price_change_1m: Optional[Decimal] = None

    class Config:
        from_attributes = True


# ========== Score Schemas ==========

class StockScoreResponse(BaseModel):
    """Schema for stock score response."""

    id: int
    date: date
    growth_score: Optional[Decimal] = None
    value_score: Optional[Decimal] = None
    quality_score: Optional[Decimal] = None
    dividend_score: Optional[Decimal] = None
    technical_score: Optional[Decimal] = None
    total_score: Optional[Decimal] = None

    class Config:
        from_attributes = True


# ========== Screening Schemas ==========

class ScreeningCriteria(BaseModel):
    """スクリーニング条件."""

    # ファンダメンタル条件
    per_min: Optional[float] = Field(None, description="PER下限")
    per_max: Optional[float] = Field(None, description="PER上限")
    pbr_min: Optional[float] = Field(None, description="PBR下限")
    pbr_max: Optional[float] = Field(None, description="PBR上限")
    peg_min: Optional[float] = Field(None, description="PEG下限")
    peg_max: Optional[float] = Field(None, description="PEG上限")
    roe_min: Optional[float] = Field(None, description="ROE下限（%）")
    eps_growth_min: Optional[float] = Field(None, description="EPS成長率下限（%）")
    revenue_growth_min: Optional[float] = Field(None, description="売上高成長率下限（%）")
    operating_margin_min: Optional[float] = Field(None, description="営業利益率下限（%）")

    # 財務健全性
    equity_ratio_min: Optional[float] = Field(None, description="自己資本比率下限（%）")
    current_ratio_min: Optional[float] = Field(None, description="流動比率下限")
    debt_to_equity_max: Optional[float] = Field(None, description="有利子負債比率上限")
    operating_cf_positive: Optional[bool] = Field(None, description="営業CFがプラスのみ")

    # 配当条件
    dividend_yield_min: Optional[float] = Field(None, description="配当利回り下限（%）")
    dividend_yield_max: Optional[float] = Field(None, description="配当利回り上限（%）")
    consecutive_dividend_years_min: Optional[int] = Field(None, description="連続増配年数下限")
    payout_ratio_max: Optional[float] = Field(None, description="配当性向上限（%）")

    # テクニカル条件
    above_sma_50: Optional[bool] = Field(None, description="株価が50日MAより上")
    above_sma_200: Optional[bool] = Field(None, description="株価が200日MAより上")
    rsi_min: Optional[float] = Field(None, description="RSI下限")
    rsi_max: Optional[float] = Field(None, description="RSI上限")
    macd_bullish: Optional[bool] = Field(None, description="MACDが上昇トレンド")
    volume_increase_min: Optional[float] = Field(None, description="出来高増加率下限（%）")

    # その他
    market_cap_min: Optional[float] = Field(None, description="時価総額下限（億ドル）")
    market_cap_max: Optional[float] = Field(None, description="時価総額上限（億ドル）")
    sectors: Optional[List[str]] = Field(None, description="セクター絞り込み")

    # スコア条件
    total_score_min: Optional[float] = Field(None, description="総合スコア下限")
    growth_score_min: Optional[float] = Field(None, description="成長スコア下限")
    value_score_min: Optional[float] = Field(None, description="割安スコア下限")
    quality_score_min: Optional[float] = Field(None, description="財務健全スコア下限")


class ScreeningResultItem(BaseModel):
    """スクリーニング結果の1銘柄."""

    ticker: str
    name: str
    sector: Optional[str] = None
    price: Optional[Decimal] = None
    market_cap: Optional[Decimal] = None

    # 主要指標
    pe_ratio: Optional[Decimal] = None
    peg_ratio: Optional[Decimal] = None
    roe: Optional[Decimal] = None
    eps_growth: Optional[Decimal] = None
    dividend_yield: Optional[Decimal] = None

    # スコア
    total_score: Optional[Decimal] = None
    growth_score: Optional[Decimal] = None
    value_score: Optional[Decimal] = None
    quality_score: Optional[Decimal] = None
    dividend_score: Optional[Decimal] = None
    technical_score: Optional[Decimal] = None


class ScreeningResponse(BaseModel):
    """スクリーニング結果レスポンス."""

    total_count: int
    results: List[ScreeningResultItem]
    criteria_used: ScreeningCriteria


# ========== Stock Detail Schemas ==========

class StockDetailResponse(BaseModel):
    """銘柄詳細レスポンス."""

    stock: StockResponse
    latest_price: Optional[Decimal] = None
    price_change_1d: Optional[Decimal] = None
    price_change_1m: Optional[Decimal] = None
    latest_financials: Optional[FinancialDataResponse] = None
    latest_technicals: Optional[TechnicalDataResponse] = None
    latest_score: Optional[StockScoreResponse] = None
    financial_history: List[FinancialDataResponse] = []


# ========== Market Overview Schemas ==========

class MarketOverview(BaseModel):
    """市場概況."""

    sp500_price: Optional[Decimal] = None
    sp500_change: Optional[Decimal] = None
    nasdaq_price: Optional[Decimal] = None
    nasdaq_change: Optional[Decimal] = None
    updated_at: datetime


class TopStockItem(BaseModel):
    """注目銘柄アイテム."""

    ticker: str
    name: str
    sector: Optional[str] = None
    price: Optional[Decimal] = None
    total_score: Decimal
    primary_reason: str  # なぜ注目されているか


class DashboardResponse(BaseModel):
    """ダッシュボードレスポンス."""

    market_overview: Optional[MarketOverview] = None
    top_stocks: List[TopStockItem] = []
    growth_stocks: List[ScreeningResultItem] = []
    value_stocks: List[ScreeningResultItem] = []
    dividend_stocks: List[ScreeningResultItem] = []
