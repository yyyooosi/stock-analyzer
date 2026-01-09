"""Financial API integration service."""
import asyncio
from abc import ABC, abstractmethod
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Dict, List, Any

import httpx

from app.core.config import get_settings


class FinancialAPIBase(ABC):
    """Base class for financial API providers."""

    @abstractmethod
    async def get_stock_profile(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get stock profile/company information."""
        pass

    @abstractmethod
    async def get_quote(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get current stock quote."""
        pass

    @abstractmethod
    async def get_historical_prices(
        self, ticker: str, start_date: date, end_date: date
    ) -> List[Dict[str, Any]]:
        """Get historical price data."""
        pass

    @abstractmethod
    async def get_financial_statements(
        self, ticker: str, period: str = "annual"
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Get financial statements (income, balance, cash flow)."""
        pass

    @abstractmethod
    async def get_key_metrics(
        self, ticker: str, period: str = "annual"
    ) -> List[Dict[str, Any]]:
        """Get key financial metrics."""
        pass


class FMPClient(FinancialAPIBase):
    """Financial Modeling Prep API client."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = get_settings().fmp_base_url
        self.client = httpx.AsyncClient(timeout=30.0)

    async def _request(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        """Make API request."""
        if params is None:
            params = {}
        params["apikey"] = self.api_key

        url = f"{self.base_url}/{endpoint}"
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        return response.json()

    async def get_stock_profile(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get company profile."""
        try:
            data = await self._request(f"profile/{ticker}")
            if data and len(data) > 0:
                profile = data[0]
                return {
                    "ticker": profile.get("symbol"),
                    "name": profile.get("companyName"),
                    "sector": profile.get("sector"),
                    "industry": profile.get("industry"),
                    "market_cap": profile.get("mktCap"),
                    "exchange": profile.get("exchangeShortName"),
                    "country": profile.get("country", "US"),
                    "description": profile.get("description"),
                    "logo_url": profile.get("image"),
                    "website": profile.get("website"),
                }
            return None
        except Exception as e:
            print(f"Error fetching profile for {ticker}: {e}")
            return None

    async def get_quote(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get current quote."""
        try:
            data = await self._request(f"quote/{ticker}")
            if data and len(data) > 0:
                quote = data[0]
                return {
                    "price": quote.get("price"),
                    "change": quote.get("change"),
                    "change_percent": quote.get("changesPercentage"),
                    "volume": quote.get("volume"),
                    "avg_volume": quote.get("avgVolume"),
                    "market_cap": quote.get("marketCap"),
                    "pe_ratio": quote.get("pe"),
                    "eps": quote.get("eps"),
                    "high_52w": quote.get("yearHigh"),
                    "low_52w": quote.get("yearLow"),
                }
            return None
        except Exception as e:
            print(f"Error fetching quote for {ticker}: {e}")
            return None

    async def get_historical_prices(
        self, ticker: str, start_date: date, end_date: date
    ) -> List[Dict[str, Any]]:
        """Get historical price data."""
        try:
            data = await self._request(
                f"historical-price-full/{ticker}",
                params={
                    "from": start_date.isoformat(),
                    "to": end_date.isoformat(),
                },
            )
            if data and "historical" in data:
                return [
                    {
                        "date": item.get("date"),
                        "open": item.get("open"),
                        "high": item.get("high"),
                        "low": item.get("low"),
                        "close": item.get("close"),
                        "adj_close": item.get("adjClose"),
                        "volume": item.get("volume"),
                    }
                    for item in data["historical"]
                ]
            return []
        except Exception as e:
            print(f"Error fetching historical prices for {ticker}: {e}")
            return []

    async def get_financial_statements(
        self, ticker: str, period: str = "annual"
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Get financial statements."""
        limit = 10 if period == "annual" else 20

        async def fetch_income():
            return await self._request(
                f"income-statement/{ticker}",
                params={"period": period, "limit": limit},
            )

        async def fetch_balance():
            return await self._request(
                f"balance-sheet-statement/{ticker}",
                params={"period": period, "limit": limit},
            )

        async def fetch_cashflow():
            return await self._request(
                f"cash-flow-statement/{ticker}",
                params={"period": period, "limit": limit},
            )

        try:
            income, balance, cashflow = await asyncio.gather(
                fetch_income(), fetch_balance(), fetch_cashflow()
            )

            return {
                "income_statements": income or [],
                "balance_sheets": balance or [],
                "cash_flow_statements": cashflow or [],
            }
        except Exception as e:
            print(f"Error fetching financial statements for {ticker}: {e}")
            return {"income_statements": [], "balance_sheets": [], "cash_flow_statements": []}

    async def get_key_metrics(
        self, ticker: str, period: str = "annual"
    ) -> List[Dict[str, Any]]:
        """Get key metrics."""
        try:
            limit = 10 if period == "annual" else 20
            data = await self._request(
                f"key-metrics/{ticker}",
                params={"period": period, "limit": limit},
            )

            if data:
                return [
                    {
                        "date": item.get("date"),
                        "period": item.get("period"),
                        "pe_ratio": item.get("peRatio"),
                        "pb_ratio": item.get("pbRatio"),
                        "peg_ratio": item.get("pegRatio"),
                        "ev_to_ebitda": item.get("enterpriseValueOverEBITDA"),
                        "price_to_sales": item.get("priceToSalesRatio"),
                        "roe": item.get("roe"),
                        "roa": item.get("roa"),
                        "roic": item.get("roic"),
                        "current_ratio": item.get("currentRatio"),
                        "quick_ratio": item.get("quickRatio"),
                        "debt_to_equity": item.get("debtToEquity"),
                        "dividend_yield": item.get("dividendYield"),
                        "payout_ratio": item.get("payoutRatio"),
                        "revenue_growth": item.get("revenueGrowth"),
                        "eps_growth": item.get("epsgrowth"),
                        "operating_margin": item.get("operatingProfitMargin"),
                        "net_margin": item.get("netProfitMargin"),
                    }
                    for item in data
                ]
            return []
        except Exception as e:
            print(f"Error fetching key metrics for {ticker}: {e}")
            return []

    async def get_stock_screener(
        self,
        market_cap_min: Optional[float] = None,
        market_cap_max: Optional[float] = None,
        sector: Optional[str] = None,
        exchange: str = "NYSE,NASDAQ",
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get stock screener results."""
        try:
            params = {"exchange": exchange, "limit": limit}
            if market_cap_min:
                params["marketCapMoreThan"] = market_cap_min
            if market_cap_max:
                params["marketCapLowerThan"] = market_cap_max
            if sector:
                params["sector"] = sector

            data = await self._request("stock-screener", params=params)
            return data or []
        except Exception as e:
            print(f"Error in stock screener: {e}")
            return []

    async def get_dividend_history(self, ticker: str) -> List[Dict[str, Any]]:
        """Get dividend history."""
        try:
            data = await self._request(f"historical-price-full/stock_dividend/{ticker}")
            if data and "historical" in data:
                return [
                    {
                        "date": item.get("date"),
                        "dividend": item.get("dividend"),
                        "adj_dividend": item.get("adjDividend"),
                    }
                    for item in data["historical"]
                ]
            return []
        except Exception as e:
            print(f"Error fetching dividend history for {ticker}: {e}")
            return []

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


class MockFinancialClient(FinancialAPIBase):
    """Mock client for development/testing without API keys."""

    SAMPLE_STOCKS = {
        "AAPL": {
            "name": "Apple Inc.",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "market_cap": 3000000000000,
            "price": 185.50,
            "pe_ratio": 28.5,
            "peg_ratio": 2.1,
            "roe": 0.45,
            "dividend_yield": 0.005,
        },
        "MSFT": {
            "name": "Microsoft Corporation",
            "sector": "Technology",
            "industry": "Software",
            "market_cap": 2800000000000,
            "price": 378.20,
            "pe_ratio": 35.2,
            "peg_ratio": 2.4,
            "roe": 0.38,
            "dividend_yield": 0.008,
        },
        "GOOGL": {
            "name": "Alphabet Inc.",
            "sector": "Technology",
            "industry": "Internet Services",
            "market_cap": 1900000000000,
            "price": 142.30,
            "pe_ratio": 25.1,
            "peg_ratio": 1.2,
            "roe": 0.25,
            "dividend_yield": 0.0,
        },
        "AMZN": {
            "name": "Amazon.com Inc.",
            "sector": "Consumer Cyclical",
            "industry": "Internet Retail",
            "market_cap": 1550000000000,
            "price": 152.80,
            "pe_ratio": 62.3,
            "peg_ratio": 1.8,
            "roe": 0.12,
            "dividend_yield": 0.0,
        },
        "JNJ": {
            "name": "Johnson & Johnson",
            "sector": "Healthcare",
            "industry": "Drug Manufacturers",
            "market_cap": 380000000000,
            "price": 157.90,
            "pe_ratio": 15.2,
            "peg_ratio": 2.8,
            "roe": 0.22,
            "dividend_yield": 0.029,
        },
        "JPM": {
            "name": "JPMorgan Chase & Co.",
            "sector": "Financial Services",
            "industry": "Banks",
            "market_cap": 520000000000,
            "price": 182.40,
            "pe_ratio": 11.5,
            "peg_ratio": 1.9,
            "roe": 0.15,
            "dividend_yield": 0.025,
        },
        "V": {
            "name": "Visa Inc.",
            "sector": "Financial Services",
            "industry": "Credit Services",
            "market_cap": 540000000000,
            "price": 268.70,
            "pe_ratio": 30.8,
            "peg_ratio": 1.6,
            "roe": 0.42,
            "dividend_yield": 0.008,
        },
        "PG": {
            "name": "Procter & Gamble Co.",
            "sector": "Consumer Defensive",
            "industry": "Household Products",
            "market_cap": 380000000000,
            "price": 161.20,
            "pe_ratio": 26.4,
            "peg_ratio": 3.1,
            "roe": 0.32,
            "dividend_yield": 0.024,
        },
        "NVDA": {
            "name": "NVIDIA Corporation",
            "sector": "Technology",
            "industry": "Semiconductors",
            "market_cap": 1200000000000,
            "price": 485.50,
            "pe_ratio": 65.2,
            "peg_ratio": 0.9,
            "roe": 0.55,
            "dividend_yield": 0.0004,
        },
        "KO": {
            "name": "The Coca-Cola Company",
            "sector": "Consumer Defensive",
            "industry": "Beverages",
            "market_cap": 260000000000,
            "price": 60.80,
            "pe_ratio": 24.5,
            "peg_ratio": 3.5,
            "roe": 0.42,
            "dividend_yield": 0.030,
        },
    }

    async def get_stock_profile(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get mock stock profile."""
        if ticker.upper() in self.SAMPLE_STOCKS:
            stock = self.SAMPLE_STOCKS[ticker.upper()]
            return {
                "ticker": ticker.upper(),
                "name": stock["name"],
                "sector": stock["sector"],
                "industry": stock["industry"],
                "market_cap": stock["market_cap"],
                "exchange": "NASDAQ" if ticker.upper() in ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"] else "NYSE",
                "country": "US",
                "description": f"{stock['name']} is a leading company in the {stock['industry']} industry.",
                "logo_url": None,
                "website": f"https://www.{ticker.lower()}.com",
            }
        return None

    async def get_quote(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get mock quote."""
        if ticker.upper() in self.SAMPLE_STOCKS:
            stock = self.SAMPLE_STOCKS[ticker.upper()]
            return {
                "price": stock["price"],
                "change": stock["price"] * 0.01,
                "change_percent": 1.0,
                "volume": 50000000,
                "avg_volume": 45000000,
                "market_cap": stock["market_cap"],
                "pe_ratio": stock["pe_ratio"],
                "eps": stock["price"] / stock["pe_ratio"],
                "high_52w": stock["price"] * 1.2,
                "low_52w": stock["price"] * 0.7,
            }
        return None

    async def get_historical_prices(
        self, ticker: str, start_date: date, end_date: date
    ) -> List[Dict[str, Any]]:
        """Get mock historical prices."""
        if ticker.upper() not in self.SAMPLE_STOCKS:
            return []

        base_price = self.SAMPLE_STOCKS[ticker.upper()]["price"]
        prices = []
        current_date = end_date
        price = base_price

        while current_date >= start_date:
            if current_date.weekday() < 5:  # Only weekdays
                daily_change = (hash(f"{ticker}{current_date}") % 100 - 50) / 1000
                price = price * (1 + daily_change)
                prices.append({
                    "date": current_date.isoformat(),
                    "open": round(price * 0.998, 2),
                    "high": round(price * 1.01, 2),
                    "low": round(price * 0.99, 2),
                    "close": round(price, 2),
                    "adj_close": round(price, 2),
                    "volume": 50000000 + (hash(f"{ticker}{current_date}vol") % 20000000),
                })
            current_date = date(
                current_date.year,
                current_date.month,
                current_date.day - 1 if current_date.day > 1 else 28,
            )
            if current_date.day == 28 and current_date.month > 1:
                current_date = date(current_date.year, current_date.month - 1, 28)

        return prices[:min(len(prices), 252)]  # Max 1 year

    async def get_financial_statements(
        self, ticker: str, period: str = "annual"
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Get mock financial statements."""
        if ticker.upper() not in self.SAMPLE_STOCKS:
            return {"income_statements": [], "balance_sheets": [], "cash_flow_statements": []}

        stock = self.SAMPLE_STOCKS[ticker.upper()]
        revenue_base = stock["market_cap"] / 10

        income_statements = []
        balance_sheets = []
        cash_flow_statements = []

        for i in range(5):
            year = 2024 - i
            revenue = revenue_base * (0.9 ** i)

            income_statements.append({
                "date": f"{year}-12-31",
                "revenue": revenue,
                "grossProfit": revenue * 0.4,
                "operatingIncome": revenue * 0.25,
                "netIncome": revenue * 0.2,
                "eps": stock["price"] / stock["pe_ratio"] * (0.95 ** i),
            })

            balance_sheets.append({
                "date": f"{year}-12-31",
                "totalAssets": stock["market_cap"] * 0.8,
                "totalLiabilities": stock["market_cap"] * 0.4,
                "totalEquity": stock["market_cap"] * 0.4,
                "currentAssets": stock["market_cap"] * 0.3,
                "currentLiabilities": stock["market_cap"] * 0.15,
            })

            cash_flow_statements.append({
                "date": f"{year}-12-31",
                "operatingCashFlow": revenue * 0.25,
                "capitalExpenditure": -revenue * 0.05,
                "freeCashFlow": revenue * 0.20,
            })

        return {
            "income_statements": income_statements,
            "balance_sheets": balance_sheets,
            "cash_flow_statements": cash_flow_statements,
        }

    async def get_key_metrics(
        self, ticker: str, period: str = "annual"
    ) -> List[Dict[str, Any]]:
        """Get mock key metrics."""
        if ticker.upper() not in self.SAMPLE_STOCKS:
            return []

        stock = self.SAMPLE_STOCKS[ticker.upper()]
        metrics = []

        for i in range(5):
            year = 2024 - i
            metrics.append({
                "date": f"{year}-12-31",
                "period": "FY",
                "pe_ratio": stock["pe_ratio"] * (1 + i * 0.05),
                "pb_ratio": stock["pe_ratio"] / 4,
                "peg_ratio": stock["peg_ratio"],
                "ev_to_ebitda": stock["pe_ratio"] * 0.8,
                "price_to_sales": stock["pe_ratio"] / 5,
                "roe": stock["roe"],
                "roa": stock["roe"] * 0.5,
                "roic": stock["roe"] * 0.7,
                "current_ratio": 1.8,
                "quick_ratio": 1.2,
                "debt_to_equity": 0.5,
                "dividend_yield": stock["dividend_yield"],
                "payout_ratio": stock["dividend_yield"] * stock["pe_ratio"] if stock["dividend_yield"] else 0,
                "revenue_growth": 0.15 - i * 0.02,
                "eps_growth": 0.18 - i * 0.03,
                "operating_margin": 0.25,
                "net_margin": 0.20,
            })

        return metrics

    async def get_stock_screener(
        self,
        market_cap_min: Optional[float] = None,
        market_cap_max: Optional[float] = None,
        sector: Optional[str] = None,
        exchange: str = "NYSE,NASDAQ",
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get mock screener results."""
        results = []
        for ticker, stock in self.SAMPLE_STOCKS.items():
            if market_cap_min and stock["market_cap"] < market_cap_min:
                continue
            if market_cap_max and stock["market_cap"] > market_cap_max:
                continue
            if sector and stock["sector"] != sector:
                continue

            results.append({
                "symbol": ticker,
                "companyName": stock["name"],
                "sector": stock["sector"],
                "industry": stock["industry"],
                "marketCap": stock["market_cap"],
                "price": stock["price"],
                "exchange": "NASDAQ" if ticker in ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"] else "NYSE",
            })

        return results[:limit]

    async def get_dividend_history(self, ticker: str) -> List[Dict[str, Any]]:
        """Get mock dividend history."""
        if ticker.upper() not in self.SAMPLE_STOCKS:
            return []

        stock = self.SAMPLE_STOCKS[ticker.upper()]
        if stock["dividend_yield"] == 0:
            return []

        dividends = []
        quarterly_div = stock["price"] * stock["dividend_yield"] / 4

        for i in range(20):
            year = 2024 - (i // 4)
            quarter = 4 - (i % 4)
            month = quarter * 3
            dividends.append({
                "date": f"{year}-{month:02d}-15",
                "dividend": round(quarterly_div * (0.98 ** i), 4),
                "adj_dividend": round(quarterly_div * (0.98 ** i), 4),
            })

        return dividends

    async def close(self):
        """No cleanup needed for mock client."""
        pass


def get_financial_client() -> FinancialAPIBase:
    """Get appropriate financial API client based on configuration."""
    settings = get_settings()

    if settings.fmp_api_key:
        return FMPClient(settings.fmp_api_key)
    else:
        # Use mock client if no API key is configured
        return MockFinancialClient()
