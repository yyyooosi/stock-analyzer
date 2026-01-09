"""Stock scoring engine."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional, Dict, Any, List
import json


@dataclass
class ScoreBreakdown:
    """Score breakdown for a category."""

    category: str
    score: float
    max_score: float
    weight: float
    weighted_score: float
    details: List[Dict[str, Any]]


@dataclass
class StockScoreResult:
    """Complete stock scoring result."""

    ticker: str
    total_score: float
    growth_score: float
    value_score: float
    quality_score: float
    dividend_score: float
    technical_score: float
    breakdown: List[ScoreBreakdown]
    primary_strengths: List[str]


class ScoringEngine:
    """
    銘柄スコアリングエンジン

    カテゴリ別配点:
    - 成長性: 30点
    - 割安性: 25点
    - 財務健全性: 20点
    - 配当: 10点
    - テクニカル: 15点
    合計: 100点
    """

    # カテゴリ別の重み付け
    WEIGHTS = {
        "growth": 0.30,
        "value": 0.25,
        "quality": 0.20,
        "dividend": 0.10,
        "technical": 0.15,
    }

    def __init__(self):
        self.score_details: Dict[str, List[Dict[str, Any]]] = {}

    def calculate_score(
        self,
        financials: Dict[str, Any],
        technicals: Dict[str, Any],
        quote: Dict[str, Any],
    ) -> StockScoreResult:
        """
        総合スコアを計算する。

        Args:
            financials: 財務データ（key_metrics, statements）
            technicals: テクニカルデータ（価格、MA、RSI等）
            quote: 現在の株価情報

        Returns:
            StockScoreResult: 計算結果
        """
        self.score_details = {
            "growth": [],
            "value": [],
            "quality": [],
            "dividend": [],
            "technical": [],
        }

        # 各カテゴリのスコアを計算（0-100の正規化スコア）
        growth_score = self._calculate_growth_score(financials)
        value_score = self._calculate_value_score(financials, quote)
        quality_score = self._calculate_quality_score(financials)
        dividend_score = self._calculate_dividend_score(financials)
        technical_score = self._calculate_technical_score(technicals, quote)

        # 加重平均で総合スコアを計算
        total_score = (
            growth_score * self.WEIGHTS["growth"]
            + value_score * self.WEIGHTS["value"]
            + quality_score * self.WEIGHTS["quality"]
            + dividend_score * self.WEIGHTS["dividend"]
            + technical_score * self.WEIGHTS["technical"]
        )

        # ブレイクダウンを作成
        breakdowns = []
        for category, weight in self.WEIGHTS.items():
            score = {
                "growth": growth_score,
                "value": value_score,
                "quality": quality_score,
                "dividend": dividend_score,
                "technical": technical_score,
            }[category]

            breakdowns.append(ScoreBreakdown(
                category=category,
                score=score,
                max_score=100,
                weight=weight,
                weighted_score=score * weight,
                details=self.score_details.get(category, []),
            ))

        # 主な強みを特定
        strengths = self._identify_strengths(
            growth_score, value_score, quality_score, dividend_score, technical_score
        )

        return StockScoreResult(
            ticker=financials.get("ticker", ""),
            total_score=round(total_score, 2),
            growth_score=round(growth_score, 2),
            value_score=round(value_score, 2),
            quality_score=round(quality_score, 2),
            dividend_score=round(dividend_score, 2),
            technical_score=round(technical_score, 2),
            breakdown=breakdowns,
            primary_strengths=strengths,
        )

    def _calculate_growth_score(self, financials: Dict[str, Any]) -> float:
        """成長性スコアを計算（0-100）."""
        score = 0.0
        max_score = 100.0

        metrics = financials.get("key_metrics", {})

        # EPS成長率 (最大35点)
        eps_growth = metrics.get("eps_growth")
        if eps_growth is not None:
            if eps_growth > 0.25:
                points = 35
            elif eps_growth > 0.15:
                points = 28
            elif eps_growth > 0.10:
                points = 21
            elif eps_growth > 0.05:
                points = 14
            elif eps_growth > 0:
                points = 7
            else:
                points = 0
            score += points
            self.score_details["growth"].append({
                "metric": "EPS成長率",
                "value": f"{eps_growth * 100:.1f}%",
                "points": points,
                "max_points": 35,
            })

        # 売上高成長率 (最大35点)
        revenue_growth = metrics.get("revenue_growth")
        if revenue_growth is not None:
            if revenue_growth > 0.20:
                points = 35
            elif revenue_growth > 0.12:
                points = 28
            elif revenue_growth > 0.08:
                points = 21
            elif revenue_growth > 0.05:
                points = 14
            elif revenue_growth > 0:
                points = 7
            else:
                points = 0
            score += points
            self.score_details["growth"].append({
                "metric": "売上高成長率",
                "value": f"{revenue_growth * 100:.1f}%",
                "points": points,
                "max_points": 35,
            })

        # 営業利益率 (最大30点)
        operating_margin = metrics.get("operating_margin")
        if operating_margin is not None:
            if operating_margin > 0.25:
                points = 30
            elif operating_margin > 0.18:
                points = 24
            elif operating_margin > 0.12:
                points = 18
            elif operating_margin > 0.08:
                points = 12
            elif operating_margin > 0:
                points = 6
            else:
                points = 0
            score += points
            self.score_details["growth"].append({
                "metric": "営業利益率",
                "value": f"{operating_margin * 100:.1f}%",
                "points": points,
                "max_points": 30,
            })

        return min(score, max_score)

    def _calculate_value_score(
        self, financials: Dict[str, Any], quote: Dict[str, Any]
    ) -> float:
        """割安性スコアを計算（0-100）."""
        score = 0.0
        max_score = 100.0

        metrics = financials.get("key_metrics", {})

        # PER (最大30点) - 低いほど良い
        pe_ratio = metrics.get("pe_ratio") or quote.get("pe_ratio")
        if pe_ratio is not None and pe_ratio > 0:
            if pe_ratio < 12:
                points = 30
            elif pe_ratio < 18:
                points = 24
            elif pe_ratio < 25:
                points = 18
            elif pe_ratio < 35:
                points = 12
            elif pe_ratio < 50:
                points = 6
            else:
                points = 0
            score += points
            self.score_details["value"].append({
                "metric": "PER",
                "value": f"{pe_ratio:.1f}",
                "points": points,
                "max_points": 30,
            })

        # PEG (最大35点) - 1未満が理想的
        peg_ratio = metrics.get("peg_ratio")
        if peg_ratio is not None and peg_ratio > 0:
            if peg_ratio < 0.8:
                points = 35
            elif peg_ratio < 1.0:
                points = 28
            elif peg_ratio < 1.5:
                points = 21
            elif peg_ratio < 2.0:
                points = 14
            elif peg_ratio < 3.0:
                points = 7
            else:
                points = 0
            score += points
            self.score_details["value"].append({
                "metric": "PEG",
                "value": f"{peg_ratio:.2f}",
                "points": points,
                "max_points": 35,
            })

        # PBR (最大20点) - 低いほど良い
        pb_ratio = metrics.get("pb_ratio")
        if pb_ratio is not None and pb_ratio > 0:
            if pb_ratio < 1.5:
                points = 20
            elif pb_ratio < 3.0:
                points = 15
            elif pb_ratio < 5.0:
                points = 10
            elif pb_ratio < 8.0:
                points = 5
            else:
                points = 0
            score += points
            self.score_details["value"].append({
                "metric": "PBR",
                "value": f"{pb_ratio:.2f}",
                "points": points,
                "max_points": 20,
            })

        # EV/EBITDA (最大15点)
        ev_to_ebitda = metrics.get("ev_to_ebitda")
        if ev_to_ebitda is not None and ev_to_ebitda > 0:
            if ev_to_ebitda < 8:
                points = 15
            elif ev_to_ebitda < 12:
                points = 12
            elif ev_to_ebitda < 16:
                points = 8
            elif ev_to_ebitda < 20:
                points = 4
            else:
                points = 0
            score += points
            self.score_details["value"].append({
                "metric": "EV/EBITDA",
                "value": f"{ev_to_ebitda:.1f}",
                "points": points,
                "max_points": 15,
            })

        return min(score, max_score)

    def _calculate_quality_score(self, financials: Dict[str, Any]) -> float:
        """財務健全性スコアを計算（0-100）."""
        score = 0.0
        max_score = 100.0

        metrics = financials.get("key_metrics", {})

        # ROE (最大30点)
        roe = metrics.get("roe")
        if roe is not None:
            if roe > 0.25:
                points = 30
            elif roe > 0.18:
                points = 24
            elif roe > 0.12:
                points = 18
            elif roe > 0.08:
                points = 12
            elif roe > 0:
                points = 6
            else:
                points = 0
            score += points
            self.score_details["quality"].append({
                "metric": "ROE",
                "value": f"{roe * 100:.1f}%",
                "points": points,
                "max_points": 30,
            })

        # 流動比率 (最大25点)
        current_ratio = metrics.get("current_ratio")
        if current_ratio is not None:
            if current_ratio >= 2.0:
                points = 25
            elif current_ratio >= 1.5:
                points = 20
            elif current_ratio >= 1.2:
                points = 15
            elif current_ratio >= 1.0:
                points = 10
            else:
                points = 0
            score += points
            self.score_details["quality"].append({
                "metric": "流動比率",
                "value": f"{current_ratio:.2f}",
                "points": points,
                "max_points": 25,
            })

        # 有利子負債比率 (最大25点) - 低いほど良い
        debt_to_equity = metrics.get("debt_to_equity")
        if debt_to_equity is not None:
            if debt_to_equity < 0.3:
                points = 25
            elif debt_to_equity < 0.6:
                points = 20
            elif debt_to_equity < 1.0:
                points = 15
            elif debt_to_equity < 1.5:
                points = 10
            elif debt_to_equity < 2.0:
                points = 5
            else:
                points = 0
            score += points
            self.score_details["quality"].append({
                "metric": "有利子負債比率",
                "value": f"{debt_to_equity:.2f}",
                "points": points,
                "max_points": 25,
            })

        # ROIC (最大20点)
        roic = metrics.get("roic")
        if roic is not None:
            if roic > 0.20:
                points = 20
            elif roic > 0.15:
                points = 16
            elif roic > 0.10:
                points = 12
            elif roic > 0.05:
                points = 8
            elif roic > 0:
                points = 4
            else:
                points = 0
            score += points
            self.score_details["quality"].append({
                "metric": "ROIC",
                "value": f"{roic * 100:.1f}%",
                "points": points,
                "max_points": 20,
            })

        return min(score, max_score)

    def _calculate_dividend_score(self, financials: Dict[str, Any]) -> float:
        """配当スコアを計算（0-100）."""
        score = 0.0
        max_score = 100.0

        metrics = financials.get("key_metrics", {})

        # 配当利回り (最大50点)
        dividend_yield = metrics.get("dividend_yield")
        if dividend_yield is not None and dividend_yield > 0:
            if dividend_yield > 0.04:
                points = 50
            elif dividend_yield > 0.03:
                points = 40
            elif dividend_yield > 0.02:
                points = 30
            elif dividend_yield > 0.01:
                points = 20
            elif dividend_yield > 0.005:
                points = 10
            else:
                points = 5
            score += points
            self.score_details["dividend"].append({
                "metric": "配当利回り",
                "value": f"{dividend_yield * 100:.2f}%",
                "points": points,
                "max_points": 50,
            })
        else:
            # 配当なしの場合は中立的なスコア
            score += 25
            self.score_details["dividend"].append({
                "metric": "配当利回り",
                "value": "なし",
                "points": 25,
                "max_points": 50,
            })

        # 配当性向 (最大50点) - 30-60%が理想的
        payout_ratio = metrics.get("payout_ratio")
        if payout_ratio is not None and payout_ratio > 0:
            if 0.30 <= payout_ratio <= 0.60:
                points = 50
            elif 0.20 <= payout_ratio < 0.30 or 0.60 < payout_ratio <= 0.75:
                points = 40
            elif 0.10 <= payout_ratio < 0.20 or 0.75 < payout_ratio <= 0.85:
                points = 25
            elif payout_ratio < 0.10:
                points = 15
            else:
                points = 10  # 85%以上は持続可能性に懸念
            score += points
            self.score_details["dividend"].append({
                "metric": "配当性向",
                "value": f"{payout_ratio * 100:.1f}%",
                "points": points,
                "max_points": 50,
            })
        else:
            score += 25
            self.score_details["dividend"].append({
                "metric": "配当性向",
                "value": "N/A",
                "points": 25,
                "max_points": 50,
            })

        return min(score, max_score)

    def _calculate_technical_score(
        self, technicals: Dict[str, Any], quote: Dict[str, Any]
    ) -> float:
        """テクニカルスコアを計算（0-100）."""
        score = 0.0
        max_score = 100.0

        current_price = quote.get("price", 0)

        # 50日移動平均との比較 (最大25点)
        sma_50 = technicals.get("sma_50")
        if sma_50 and current_price:
            if current_price > sma_50:
                points = 25
                status = "上回る"
            else:
                points = 5
                status = "下回る"
            score += points
            self.score_details["technical"].append({
                "metric": "50日MA",
                "value": status,
                "points": points,
                "max_points": 25,
            })

        # 200日移動平均との比較 (最大25点)
        sma_200 = technicals.get("sma_200")
        if sma_200 and current_price:
            if current_price > sma_200:
                points = 25
                status = "上回る"
            else:
                points = 5
                status = "下回る"
            score += points
            self.score_details["technical"].append({
                "metric": "200日MA",
                "value": status,
                "points": points,
                "max_points": 25,
            })

        # RSI (最大25点) - 30-70が理想的
        rsi = technicals.get("rsi_14")
        if rsi is not None:
            if 40 <= rsi <= 60:
                points = 25
            elif 30 <= rsi < 40 or 60 < rsi <= 70:
                points = 20
            elif 25 <= rsi < 30 or 70 < rsi <= 75:
                points = 12
            elif rsi < 25:
                points = 8  # 売られすぎ
            else:
                points = 5  # 買われすぎ
            score += points
            self.score_details["technical"].append({
                "metric": "RSI(14)",
                "value": f"{rsi:.1f}",
                "points": points,
                "max_points": 25,
            })

        # MACD (最大25点)
        macd = technicals.get("macd")
        macd_signal = technicals.get("macd_signal")
        if macd is not None and macd_signal is not None:
            if macd > macd_signal and macd > 0:
                points = 25  # 強い上昇トレンド
                status = "強気"
            elif macd > macd_signal:
                points = 18  # 上昇トレンド
                status = "上昇転換"
            elif macd < macd_signal and macd < 0:
                points = 5  # 下降トレンド
                status = "弱気"
            else:
                points = 10  # 下降転換
                status = "下降転換"
            score += points
            self.score_details["technical"].append({
                "metric": "MACD",
                "value": status,
                "points": points,
                "max_points": 25,
            })

        return min(score, max_score)

    def _identify_strengths(
        self,
        growth_score: float,
        value_score: float,
        quality_score: float,
        dividend_score: float,
        technical_score: float,
    ) -> List[str]:
        """主な強みを特定."""
        strengths = []

        scores = {
            "高成長": growth_score,
            "割安": value_score,
            "財務健全": quality_score,
            "高配当": dividend_score,
            "テクニカル良好": technical_score,
        }

        # スコアが70以上のものを強みとして抽出
        for name, score in scores.items():
            if score >= 70:
                strengths.append(name)

        # 強みがない場合は最も高いスコアのものを1つ追加
        if not strengths:
            best = max(scores.items(), key=lambda x: x[1])
            if best[1] >= 50:
                strengths.append(best[0])

        return strengths

    def score_to_json(self, result: StockScoreResult) -> str:
        """スコア結果をJSON形式に変換."""
        breakdown_data = []
        for b in result.breakdown:
            breakdown_data.append({
                "category": b.category,
                "score": b.score,
                "max_score": b.max_score,
                "weight": b.weight,
                "weighted_score": b.weighted_score,
                "details": b.details,
            })

        return json.dumps({
            "ticker": result.ticker,
            "total_score": result.total_score,
            "growth_score": result.growth_score,
            "value_score": result.value_score,
            "quality_score": result.quality_score,
            "dividend_score": result.dividend_score,
            "technical_score": result.technical_score,
            "breakdown": breakdown_data,
            "primary_strengths": result.primary_strengths,
        }, ensure_ascii=False)
