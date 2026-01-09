'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { TrendingUp, DollarSign, Shield, PieChart, ChevronRight } from 'lucide-react';
import { MarketOverview } from '@/components/MarketOverview';
import { StockCard } from '@/components/StockCard';
import { DashboardData, ScreeningResultItem, TopStockItem } from '@/types/stock';

// Mock data for demo (API未接続時)
const mockDashboardData: DashboardData = {
  marketOverview: {
    sp500Price: 4890.5,
    sp500Change: 0.85,
    nasdaqPrice: 15420.3,
    nasdaqChange: 1.12,
    updatedAt: new Date().toISOString(),
  },
  topStocks: [
    { ticker: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology', price: 485.5, totalScore: 85, primaryReason: '高成長, テクニカル良好' },
    { ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology', price: 185.5, totalScore: 78, primaryReason: '財務健全, 高配当' },
    { ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology', price: 378.2, totalScore: 76, primaryReason: '高成長, 財務健全' },
    { ticker: 'V', name: 'Visa Inc.', sector: 'Financial Services', price: 268.7, totalScore: 74, primaryReason: '高ROE, 安定成長' },
    { ticker: 'JNJ', name: 'Johnson & Johnson', sector: 'Healthcare', price: 157.9, totalScore: 72, primaryReason: '高配当, 財務健全' },
  ],
  growthStocks: [
    { ticker: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology', price: 485.5, peRatio: 65.2, roe: 55, epsGrowth: 40, totalScore: 85, growthScore: 95 },
    { ticker: 'GOOGL', name: 'Alphabet Inc.', sector: 'Technology', price: 142.3, peRatio: 25.1, roe: 25, epsGrowth: 25, totalScore: 70, growthScore: 82 },
  ],
  valueStocks: [
    { ticker: 'JPM', name: 'JPMorgan Chase & Co.', sector: 'Financial Services', price: 182.4, peRatio: 11.5, roe: 15, dividendYield: 2.5, totalScore: 68, valueScore: 78 },
    { ticker: 'JNJ', name: 'Johnson & Johnson', sector: 'Healthcare', price: 157.9, peRatio: 15.2, roe: 22, dividendYield: 2.9, totalScore: 72, valueScore: 75 },
  ],
  dividendStocks: [
    { ticker: 'KO', name: 'The Coca-Cola Company', sector: 'Consumer Defensive', price: 60.8, peRatio: 24.5, dividendYield: 3.0, totalScore: 65, dividendScore: 85 },
    { ticker: 'PG', name: 'Procter & Gamble Co.', sector: 'Consumer Defensive', price: 161.2, peRatio: 26.4, dividendYield: 2.4, totalScore: 67, dividendScore: 80 },
  ],
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData>(mockDashboardData);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // APIからデータ取得を試みる
    async function fetchData() {
      try {
        setLoading(true);
        const response = await fetch('/api/v1/dashboard');
        if (response.ok) {
          const apiData = await response.json();
          setData(apiData);
        }
      } catch {
        // APIエラー時はモックデータを使用
        console.log('Using mock data');
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const strategies = [
    {
      id: 'growth',
      name: '成長株',
      icon: TrendingUp,
      color: 'bg-green-100 text-green-700',
      description: 'EPS成長率・売上成長率が高い銘柄',
      stocks: data.growthStocks,
    },
    {
      id: 'value',
      name: '割安株',
      icon: DollarSign,
      color: 'bg-blue-100 text-blue-700',
      description: 'PER・PEG・PBRが低い銘柄',
      stocks: data.valueStocks,
    },
    {
      id: 'dividend',
      name: '高配当株',
      icon: PieChart,
      color: 'bg-purple-100 text-purple-700',
      description: '配当利回りが高く安定した銘柄',
      stocks: data.dividendStocks,
    },
    {
      id: 'quality',
      name: '財務健全株',
      icon: Shield,
      color: 'bg-amber-100 text-amber-700',
      description: 'ROE・流動比率が高く負債が少ない銘柄',
      stocks: [],
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          米国株スクリーニングツール
        </h1>
        <p className="text-gray-600 mt-2">
          精度の高いファンダメンタル × テクニカル条件で、買う価値のある米国株を自動抽出
        </p>
      </div>

      {/* Market Overview */}
      <div className="mb-8">
        <MarketOverview data={data.marketOverview} />
      </div>

      {/* Top Stocks */}
      <section className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            本日の注目銘柄 TOP5
          </h2>
          <Link
            href="/results"
            className="flex items-center text-primary-600 hover:text-primary-700"
          >
            すべて見る <ChevronRight size={18} />
          </Link>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.topStocks.slice(0, 3).map((stock) => (
            <StockCard key={stock.ticker} stock={stock} variant="featured" />
          ))}
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
          {data.topStocks.slice(3).map((stock) => (
            <StockCard key={stock.ticker} stock={stock} variant="compact" />
          ))}
        </div>
      </section>

      {/* Strategy Shortcuts */}
      <section className="mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          戦略別ショートカット
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {strategies.map((strategy) => {
            const Icon = strategy.icon;
            return (
              <Link
                key={strategy.id}
                href={`/screener?preset=${strategy.id}`}
                className="p-4 bg-white rounded-xl shadow hover:shadow-md transition-shadow border border-gray-100"
              >
                <div className="flex items-center gap-3 mb-3">
                  <div className={`p-2 rounded-lg ${strategy.color}`}>
                    <Icon size={20} />
                  </div>
                  <h3 className="font-semibold">{strategy.name}</h3>
                </div>
                <p className="text-sm text-gray-600 mb-3">
                  {strategy.description}
                </p>
                {strategy.stocks.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {strategy.stocks.slice(0, 3).map((stock) => (
                      <span
                        key={stock.ticker}
                        className="px-2 py-0.5 text-xs bg-gray-100 rounded"
                      >
                        {stock.ticker}
                      </span>
                    ))}
                  </div>
                )}
              </Link>
            );
          })}
        </div>
      </section>

      {/* Quick Actions */}
      <section className="bg-gradient-to-r from-primary-600 to-blue-600 rounded-xl p-6 text-white">
        <h2 className="text-xl font-semibold mb-2">
          カスタムスクリーニング
        </h2>
        <p className="text-primary-100 mb-4">
          PER、ROE、配当利回りなど詳細な条件を指定して銘柄を絞り込み
        </p>
        <Link
          href="/screener"
          className="inline-flex items-center gap-2 px-6 py-3 bg-white text-primary-600 rounded-lg font-medium hover:bg-primary-50 transition-colors"
        >
          スクリーニングを始める <ChevronRight size={18} />
        </Link>
      </section>
    </div>
  );
}
