"""Stock screening service."""
from decimal import Decimal
from typing import List, Optional, Dict, Any

from app.schemas.stock import ScreeningCriteria, ScreeningResultItem


class ScreenerService:
    """スクリーニングサービス."""

    def filter_stocks(
        self,
        stocks_data: List[Dict[str, Any]],
        criteria: ScreeningCriteria,
    ) -> List[ScreeningResultItem]:
        """
        条件に基づいて銘柄をフィルタリング。

        Args:
            stocks_data: 銘柄データのリスト
            criteria: スクリーニング条件

        Returns:
            フィルタリングされた銘柄リスト
        """
        results = []

        for stock in stocks_data:
            if self._matches_criteria(stock, criteria):
                results.append(self._to_result_item(stock))

        # スコア順でソート
        results.sort(key=lambda x: x.total_score or 0, reverse=True)

        return results

    def _matches_criteria(
        self, stock: Dict[str, Any], criteria: ScreeningCriteria
    ) -> bool:
        """銘柄が条件に一致するかチェック."""

        # ファンダメンタル条件
        if not self._check_range(
            stock.get("pe_ratio"), criteria.per_min, criteria.per_max
        ):
            return False

        if not self._check_range(
            stock.get("pb_ratio"), criteria.pbr_min, criteria.pbr_max
        ):
            return False

        if not self._check_range(
            stock.get("peg_ratio"), criteria.peg_min, criteria.peg_max
        ):
            return False

        if criteria.roe_min is not None:
            roe = stock.get("roe")
            if roe is None or roe < criteria.roe_min / 100:
                return False

        if criteria.eps_growth_min is not None:
            eps_growth = stock.get("eps_growth")
            if eps_growth is None or eps_growth < criteria.eps_growth_min / 100:
                return False

        if criteria.revenue_growth_min is not None:
            revenue_growth = stock.get("revenue_growth")
            if revenue_growth is None or revenue_growth < criteria.revenue_growth_min / 100:
                return False

        if criteria.operating_margin_min is not None:
            operating_margin = stock.get("operating_margin")
            if operating_margin is None or operating_margin < criteria.operating_margin_min / 100:
                return False

        # 財務健全性
        if criteria.equity_ratio_min is not None:
            equity_ratio = stock.get("equity_ratio")
            if equity_ratio is None or equity_ratio < criteria.equity_ratio_min / 100:
                return False

        if criteria.current_ratio_min is not None:
            current_ratio = stock.get("current_ratio")
            if current_ratio is None or current_ratio < criteria.current_ratio_min:
                return False

        if criteria.debt_to_equity_max is not None:
            debt_to_equity = stock.get("debt_to_equity")
            if debt_to_equity is not None and debt_to_equity > criteria.debt_to_equity_max:
                return False

        if criteria.operating_cf_positive:
            operating_cf = stock.get("operating_cash_flow")
            if operating_cf is not None and operating_cf <= 0:
                return False

        # 配当条件
        if not self._check_range(
            stock.get("dividend_yield"),
            criteria.dividend_yield_min / 100 if criteria.dividend_yield_min else None,
            criteria.dividend_yield_max / 100 if criteria.dividend_yield_max else None,
        ):
            return False

        if criteria.payout_ratio_max is not None:
            payout_ratio = stock.get("payout_ratio")
            if payout_ratio is not None and payout_ratio > criteria.payout_ratio_max / 100:
                return False

        # テクニカル条件
        if criteria.above_sma_50:
            price = stock.get("price")
            sma_50 = stock.get("sma_50")
            if price is None or sma_50 is None or price <= sma_50:
                return False

        if criteria.above_sma_200:
            price = stock.get("price")
            sma_200 = stock.get("sma_200")
            if price is None or sma_200 is None or price <= sma_200:
                return False

        if not self._check_range(
            stock.get("rsi_14"), criteria.rsi_min, criteria.rsi_max
        ):
            return False

        if criteria.macd_bullish:
            macd = stock.get("macd")
            macd_signal = stock.get("macd_signal")
            if macd is None or macd_signal is None or macd <= macd_signal:
                return False

        # その他
        if not self._check_range(
            stock.get("market_cap"),
            criteria.market_cap_min * 1_000_000_000 if criteria.market_cap_min else None,
            criteria.market_cap_max * 1_000_000_000 if criteria.market_cap_max else None,
        ):
            return False

        if criteria.sectors and stock.get("sector") not in criteria.sectors:
            return False

        # スコア条件
        if criteria.total_score_min is not None:
            total_score = stock.get("total_score")
            if total_score is None or total_score < criteria.total_score_min:
                return False

        if criteria.growth_score_min is not None:
            growth_score = stock.get("growth_score")
            if growth_score is None or growth_score < criteria.growth_score_min:
                return False

        if criteria.value_score_min is not None:
            value_score = stock.get("value_score")
            if value_score is None or value_score < criteria.value_score_min:
                return False

        if criteria.quality_score_min is not None:
            quality_score = stock.get("quality_score")
            if quality_score is None or quality_score < criteria.quality_score_min:
                return False

        return True

    def _check_range(
        self,
        value: Optional[float],
        min_val: Optional[float],
        max_val: Optional[float],
    ) -> bool:
        """値が範囲内かチェック."""
        if min_val is not None:
            if value is None or value < min_val:
                return False
        if max_val is not None:
            if value is None or value > max_val:
                return False
        return True

    def _to_result_item(self, stock: Dict[str, Any]) -> ScreeningResultItem:
        """銘柄データを結果アイテムに変換."""
        return ScreeningResultItem(
            ticker=stock.get("ticker", ""),
            name=stock.get("name", ""),
            sector=stock.get("sector"),
            price=Decimal(str(stock.get("price", 0))) if stock.get("price") else None,
            market_cap=Decimal(str(stock.get("market_cap", 0))) if stock.get("market_cap") else None,
            pe_ratio=Decimal(str(stock.get("pe_ratio", 0))) if stock.get("pe_ratio") else None,
            peg_ratio=Decimal(str(stock.get("peg_ratio", 0))) if stock.get("peg_ratio") else None,
            roe=Decimal(str(stock.get("roe", 0) * 100)) if stock.get("roe") else None,
            eps_growth=Decimal(str(stock.get("eps_growth", 0) * 100)) if stock.get("eps_growth") else None,
            dividend_yield=Decimal(str(stock.get("dividend_yield", 0) * 100)) if stock.get("dividend_yield") else None,
            total_score=Decimal(str(stock.get("total_score", 0))) if stock.get("total_score") else None,
            growth_score=Decimal(str(stock.get("growth_score", 0))) if stock.get("growth_score") else None,
            value_score=Decimal(str(stock.get("value_score", 0))) if stock.get("value_score") else None,
            quality_score=Decimal(str(stock.get("quality_score", 0))) if stock.get("quality_score") else None,
            dividend_score=Decimal(str(stock.get("dividend_score", 0))) if stock.get("dividend_score") else None,
            technical_score=Decimal(str(stock.get("technical_score", 0))) if stock.get("technical_score") else None,
        )


# プリセット条件
PRESET_CRITERIA = {
    "growth": ScreeningCriteria(
        eps_growth_min=15,
        revenue_growth_min=10,
        roe_min=15,
        peg_max=2.0,
        above_sma_50=True,
    ),
    "value": ScreeningCriteria(
        per_max=15,
        pbr_max=2.0,
        peg_max=1.0,
        roe_min=10,
        current_ratio_min=1.5,
    ),
    "dividend": ScreeningCriteria(
        dividend_yield_min=3.0,
        payout_ratio_max=70,
        roe_min=10,
        debt_to_equity_max=1.0,
    ),
    "quality": ScreeningCriteria(
        roe_min=20,
        current_ratio_min=1.5,
        debt_to_equity_max=0.5,
        operating_margin_min=15,
        operating_cf_positive=True,
    ),
}
