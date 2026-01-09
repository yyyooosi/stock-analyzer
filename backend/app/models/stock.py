"""Stock related database models."""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Numeric, Integer, DateTime, Date, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Stock(Base):
    """銘柄マスタテーブル."""

    __tablename__ = "stocks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sector: Mapped[Optional[str]] = mapped_column(String(100))
    industry: Mapped[Optional[str]] = mapped_column(String(100))
    market_cap: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    exchange: Mapped[Optional[str]] = mapped_column(String(20))
    country: Mapped[str] = mapped_column(String(10), default="US")
    description: Mapped[Optional[str]] = mapped_column(Text)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))
    website: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    financials: Mapped[list["FinancialData"]] = relationship(back_populates="stock")
    technicals: Mapped[list["TechnicalData"]] = relationship(back_populates="stock")
    scores: Mapped[list["StockScore"]] = relationship(back_populates="stock")


class FinancialData(Base):
    """財務データテーブル（四半期/年次）."""

    __tablename__ = "financials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), nullable=False)
    period_type: Mapped[str] = mapped_column(String(10))  # 'quarterly' or 'annual'
    period_date: Mapped[date] = mapped_column(Date, nullable=False)
    fiscal_year: Mapped[int] = mapped_column(Integer)
    fiscal_quarter: Mapped[Optional[int]] = mapped_column(Integer)

    # 収益性指標
    revenue: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    gross_profit: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    operating_income: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    net_income: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    eps: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4))
    eps_diluted: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4))

    # マージン
    gross_margin: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    operating_margin: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    net_margin: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))

    # バランスシート
    total_assets: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    total_liabilities: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    total_equity: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    current_assets: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    current_liabilities: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    long_term_debt: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    cash_and_equivalents: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))

    # キャッシュフロー
    operating_cash_flow: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    investing_cash_flow: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    financing_cash_flow: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))
    free_cash_flow: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 2))

    # 配当
    dividend_per_share: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4))
    dividend_yield: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    payout_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))

    # バリュエーション指標（株価依存のため日次更新が望ましい）
    pe_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    pb_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    peg_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    price_to_sales: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    ev_to_ebitda: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))

    # 効率性指標
    roe: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # Return on Equity
    roa: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # Return on Assets
    roic: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # Return on Invested Capital

    # 財務健全性指標
    current_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # 流動比率
    quick_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # 当座比率
    debt_to_equity: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # 有利子負債比率
    equity_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))  # 自己資本比率

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationship
    stock: Mapped["Stock"] = relationship(back_populates="financials")

    __table_args__ = (
        Index("ix_financials_stock_period", "stock_id", "period_date"),
    )


class TechnicalData(Base):
    """テクニカル指標テーブル（日次）."""

    __tablename__ = "technicals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)

    # OHLCV
    open: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    high: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    low: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    close: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    volume: Mapped[Optional[int]] = mapped_column(Integer)
    adj_close: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))

    # 移動平均
    sma_20: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    sma_50: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    sma_200: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    ema_12: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    ema_26: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))

    # テクニカル指標
    rsi_14: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    macd: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    macd_signal: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    macd_histogram: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))

    # ボリンジャーバンド
    bb_upper: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    bb_middle: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))
    bb_lower: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 4))

    # 出来高指標
    volume_sma_20: Mapped[Optional[int]] = mapped_column(Integer)
    volume_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))

    # 変化率
    price_change_1d: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    price_change_1w: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    price_change_1m: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    price_change_3m: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))
    price_change_1y: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 4))

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationship
    stock: Mapped["Stock"] = relationship(back_populates="technicals")

    __table_args__ = (
        Index("ix_technicals_stock_date", "stock_id", "date"),
    )


class StockScore(Base):
    """銘柄スコアテーブル."""

    __tablename__ = "scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)

    # カテゴリ別スコア（各0-100）
    growth_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))  # 成長性
    value_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))  # 割安性
    quality_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))  # 財務健全性
    dividend_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))  # 配当
    technical_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))  # テクニカル

    # 総合スコア
    total_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))

    # スコア計算の詳細（JSON形式で保存することも可能）
    score_breakdown: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationship
    stock: Mapped["Stock"] = relationship(back_populates="scores")

    __table_args__ = (
        Index("ix_scores_stock_date", "stock_id", "date"),
        Index("ix_scores_total", "total_score"),
    )


class DividendHistory(Base):
    """配当履歴テーブル."""

    __tablename__ = "dividend_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), nullable=False)
    ex_date: Mapped[date] = mapped_column(Date, nullable=False)
    payment_date: Mapped[Optional[date]] = mapped_column(Date)
    record_date: Mapped[Optional[date]] = mapped_column(Date)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
    frequency: Mapped[Optional[str]] = mapped_column(String(20))  # quarterly, annual, etc.

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_dividend_stock_date", "stock_id", "ex_date"),
    )
