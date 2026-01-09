// Stock related types

export interface Stock {
  id: number;
  ticker: string;
  name: string;
  sector?: string;
  industry?: string;
  marketCap?: number;
  exchange?: string;
  country: string;
  description?: string;
  logoUrl?: string;
  website?: string;
}

export interface StockScore {
  date: string;
  growthScore?: number;
  valueScore?: number;
  qualityScore?: number;
  dividendScore?: number;
  technicalScore?: number;
  totalScore?: number;
}

export interface FinancialData {
  periodType: string;
  periodDate: string;
  fiscalYear: number;
  revenue?: number;
  netIncome?: number;
  eps?: number;
  peRatio?: number;
  pbRatio?: number;
  pegRatio?: number;
  roe?: number;
  currentRatio?: number;
  debtToEquity?: number;
  dividendYield?: number;
  payoutRatio?: number;
}

export interface TechnicalData {
  date: string;
  open?: number;
  high?: number;
  low?: number;
  close?: number;
  volume?: number;
  sma50?: number;
  sma200?: number;
  rsi14?: number;
  macd?: number;
}

export interface ScreeningResultItem {
  ticker: string;
  name: string;
  sector?: string;
  price?: number;
  marketCap?: number;
  peRatio?: number;
  pegRatio?: number;
  roe?: number;
  epsGrowth?: number;
  dividendYield?: number;
  totalScore?: number;
  growthScore?: number;
  valueScore?: number;
  qualityScore?: number;
  dividendScore?: number;
  technicalScore?: number;
}

export interface ScreeningCriteria {
  perMin?: number;
  perMax?: number;
  pbrMin?: number;
  pbrMax?: number;
  pegMin?: number;
  pegMax?: number;
  roeMin?: number;
  epsGrowthMin?: number;
  revenueGrowthMin?: number;
  operatingMarginMin?: number;
  equityRatioMin?: number;
  currentRatioMin?: number;
  debtToEquityMax?: number;
  operatingCfPositive?: boolean;
  dividendYieldMin?: number;
  dividendYieldMax?: number;
  payoutRatioMax?: number;
  aboveSma50?: boolean;
  aboveSma200?: boolean;
  rsiMin?: number;
  rsiMax?: number;
  macdBullish?: boolean;
  marketCapMin?: number;
  marketCapMax?: number;
  sectors?: string[];
  totalScoreMin?: number;
  growthScoreMin?: number;
  valueScoreMin?: number;
  qualityScoreMin?: number;
}

export interface ScreeningResponse {
  totalCount: number;
  results: ScreeningResultItem[];
  criteriaUsed: ScreeningCriteria;
}

export interface TopStockItem {
  ticker: string;
  name: string;
  sector?: string;
  price?: number;
  totalScore: number;
  primaryReason: string;
}

export interface MarketOverview {
  sp500Price?: number;
  sp500Change?: number;
  nasdaqPrice?: number;
  nasdaqChange?: number;
  updatedAt: string;
}

export interface DashboardData {
  marketOverview?: MarketOverview;
  topStocks: TopStockItem[];
  growthStocks: ScreeningResultItem[];
  valueStocks: ScreeningResultItem[];
  dividendStocks: ScreeningResultItem[];
}

export interface StockDetail {
  stock: Stock;
  latestPrice?: number;
  priceChange1d?: number;
  priceChange1m?: number;
  latestFinancials?: FinancialData;
  latestScore?: StockScore;
  financialHistory: FinancialData[];
}

export interface PriceHistory {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}
