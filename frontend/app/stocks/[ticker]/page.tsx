'use client';

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import {
  TrendingUp,
  TrendingDown,
  Building2,
  Globe,
  ChevronLeft,
  ExternalLink,
} from 'lucide-react';
import { ScoreBar } from '@/components/ScoreBar';
import { StockDetail, StockScore } from '@/types/stock';

// Mock detail data
const mockStockDetails: Record<string, StockDetail> = {
  AAPL: {
    stock: {
      id: 1,
      ticker: 'AAPL',
      name: 'Apple Inc.',
      sector: 'Technology',
      industry: 'Consumer Electronics',
      marketCap: 3000000000000,
      exchange: 'NASDAQ',
      country: 'US',
      description:
        'Apple Inc.は、iPhoneやMac、iPad、Apple Watch、Apple TVなどのコンシューマーエレクトロニクス製品を設計・製造・販売しています。また、App Store、Apple Music、iCloudなどのサービスも提供しています。',
      website: 'https://www.apple.com',
    },
    latestPrice: 185.5,
    priceChange1d: 1.25,
    priceChange1m: 5.8,
    latestFinancials: {
      periodType: 'annual',
      periodDate: '2024-09-30',
      fiscalYear: 2024,
      revenue: 383285000000,
      netIncome: 96995000000,
      eps: 6.13,
      peRatio: 28.5,
      pbRatio: 48.2,
      pegRatio: 2.1,
      roe: 0.45,
      currentRatio: 1.07,
      debtToEquity: 1.87,
      dividendYield: 0.005,
      payoutRatio: 0.15,
    },
    latestScore: {
      date: '2024-01-15',
      growthScore: 75,
      valueScore: 60,
      qualityScore: 85,
      dividendScore: 45,
      technicalScore: 80,
      totalScore: 78,
    },
    financialHistory: [],
  },
  NVDA: {
    stock: {
      id: 2,
      ticker: 'NVDA',
      name: 'NVIDIA Corporation',
      sector: 'Technology',
      industry: 'Semiconductors',
      marketCap: 1200000000000,
      exchange: 'NASDAQ',
      country: 'US',
      description:
        'NVIDIA Corporationは、グラフィックスプロセッシングユニット(GPU)の設計・開発・販売を行う半導体企業です。ゲーミング、プロフェッショナルビジュアライゼーション、データセンター、自動運転車向けの製品を提供しています。',
      website: 'https://www.nvidia.com',
    },
    latestPrice: 485.5,
    priceChange1d: 2.35,
    priceChange1m: 15.2,
    latestFinancials: {
      periodType: 'annual',
      periodDate: '2024-01-31',
      fiscalYear: 2024,
      revenue: 60922000000,
      netIncome: 29760000000,
      eps: 12.05,
      peRatio: 65.2,
      pbRatio: 35.8,
      pegRatio: 0.9,
      roe: 0.55,
      currentRatio: 4.17,
      debtToEquity: 0.41,
      dividendYield: 0.0004,
      payoutRatio: 0.03,
    },
    latestScore: {
      date: '2024-01-15',
      growthScore: 95,
      valueScore: 45,
      qualityScore: 78,
      dividendScore: 30,
      technicalScore: 90,
      totalScore: 85,
    },
    financialHistory: [],
  },
};

export default function StockDetailPage() {
  const params = useParams();
  const ticker = (params.ticker as string)?.toUpperCase();

  const [detail, setDetail] = useState<StockDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchDetail() {
      try {
        setLoading(true);
        const response = await fetch(`/api/v1/stocks/${ticker}`);
        if (response.ok) {
          const data = await response.json();
          setDetail(data);
        } else {
          // Use mock data
          setDetail(mockStockDetails[ticker] || mockStockDetails['AAPL']);
        }
      } catch {
        setDetail(mockStockDetails[ticker] || mockStockDetails['AAPL']);
      } finally {
        setLoading(false);
      }
    }

    if (ticker) {
      fetchDetail();
    }
  }, [ticker]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4" />
          <div className="h-4 bg-gray-200 rounded w-1/2 mb-8" />
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              <div className="h-64 bg-gray-200 rounded-xl" />
              <div className="h-96 bg-gray-200 rounded-xl" />
            </div>
            <div className="space-y-6">
              <div className="h-48 bg-gray-200 rounded-xl" />
              <div className="h-64 bg-gray-200 rounded-xl" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!detail) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center py-12">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            銘柄が見つかりません
          </h1>
          <Link
            href="/"
            className="text-primary-600 hover:text-primary-700"
          >
            ダッシュボードに戻る
          </Link>
        </div>
      </div>
    );
  }

  const { stock, latestPrice, priceChange1d, latestFinancials, latestScore } =
    detail;
  const isPositive = (priceChange1d || 0) >= 0;

  const formatMarketCap = (cap?: number) => {
    if (!cap) return '-';
    if (cap >= 1e12) return `$${(cap / 1e12).toFixed(2)}T`;
    if (cap >= 1e9) return `$${(cap / 1e9).toFixed(1)}B`;
    return `$${(cap / 1e6).toFixed(1)}M`;
  };

  const formatPercent = (value?: number) => {
    if (value === undefined || value === null) return '-';
    return `${(value * 100).toFixed(2)}%`;
  };

  const scoreCategories = [
    { label: '成長性', score: latestScore?.growthScore || 0, weight: 30 },
    { label: '割安性', score: latestScore?.valueScore || 0, weight: 25 },
    { label: '財務健全性', score: latestScore?.qualityScore || 0, weight: 20 },
    { label: '配当', score: latestScore?.dividendScore || 0, weight: 10 },
    { label: 'テクニカル', score: latestScore?.technicalScore || 0, weight: 15 },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Back button */}
      <Link
        href="/"
        className="inline-flex items-center text-gray-600 hover:text-primary-600 mb-6"
      >
        <ChevronLeft size={20} />
        戻る
      </Link>

      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold text-gray-900">{stock.ticker}</h1>
            <span className="px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm">
              {stock.exchange}
            </span>
          </div>
          <p className="text-xl text-gray-600">{stock.name}</p>
          <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <Building2 size={14} />
              {stock.sector}
            </span>
            {stock.website && (
              <a
                href={stock.website}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-1 text-primary-600 hover:underline"
              >
                <Globe size={14} />
                公式サイト
                <ExternalLink size={12} />
              </a>
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow min-w-[200px]">
          <div className="text-3xl font-bold">
            ${latestPrice?.toFixed(2) || '-'}
          </div>
          <div
            className={`flex items-center gap-1 ${
              isPositive ? 'text-green-600' : 'text-red-600'
            }`}
          >
            {isPositive ? <TrendingUp size={18} /> : <TrendingDown size={18} />}
            <span className="font-medium">
              {isPositive ? '+' : ''}
              {priceChange1d?.toFixed(2)}%
            </span>
            <span className="text-gray-500 text-sm ml-1">本日</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Score Section */}
          <div className="bg-white rounded-xl p-6 shadow">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-semibold">総合スコア</h2>
              <div className="text-center">
                <div className="text-4xl font-bold text-primary-600">
                  {latestScore?.totalScore?.toFixed(0) || '-'}
                </div>
                <div className="text-sm text-gray-500">/ 100</div>
              </div>
            </div>

            <div className="space-y-4">
              {scoreCategories.map((category) => (
                <div key={category.label}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-gray-600">
                      {category.label}{' '}
                      <span className="text-gray-400">({category.weight}%)</span>
                    </span>
                    <span className="font-medium">{category.score.toFixed(1)}</span>
                  </div>
                  <ScoreBar score={category.score} size="md" showValue={false} />
                </div>
              ))}
            </div>
          </div>

          {/* Company Description */}
          <div className="bg-white rounded-xl p-6 shadow">
            <h2 className="text-xl font-semibold mb-4">企業概要</h2>
            <p className="text-gray-600 leading-relaxed">{stock.description}</p>
          </div>

          {/* Financial Data */}
          <div className="bg-white rounded-xl p-6 shadow">
            <h2 className="text-xl font-semibold mb-4">主要財務指標</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">PER</div>
                <div className="text-lg font-semibold">
                  {latestFinancials?.peRatio?.toFixed(1) || '-'}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">PBR</div>
                <div className="text-lg font-semibold">
                  {latestFinancials?.pbRatio?.toFixed(1) || '-'}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">PEG</div>
                <div className="text-lg font-semibold">
                  {latestFinancials?.pegRatio?.toFixed(2) || '-'}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">ROE</div>
                <div className="text-lg font-semibold">
                  {formatPercent(latestFinancials?.roe)}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">流動比率</div>
                <div className="text-lg font-semibold">
                  {latestFinancials?.currentRatio?.toFixed(2) || '-'}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">有利子負債比率</div>
                <div className="text-lg font-semibold">
                  {latestFinancials?.debtToEquity?.toFixed(2) || '-'}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">配当利回り</div>
                <div className="text-lg font-semibold">
                  {formatPercent(latestFinancials?.dividendYield)}
                </div>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-500">配当性向</div>
                <div className="text-lg font-semibold">
                  {formatPercent(latestFinancials?.payoutRatio)}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Quick Stats */}
          <div className="bg-white rounded-xl p-6 shadow">
            <h3 className="font-semibold mb-4">基本情報</h3>
            <dl className="space-y-3">
              <div className="flex justify-between">
                <dt className="text-gray-500">時価総額</dt>
                <dd className="font-medium">{formatMarketCap(stock.marketCap)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">セクター</dt>
                <dd className="font-medium">{stock.sector || '-'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">業種</dt>
                <dd className="font-medium">{stock.industry || '-'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">取引所</dt>
                <dd className="font-medium">{stock.exchange || '-'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">EPS</dt>
                <dd className="font-medium">
                  ${latestFinancials?.eps?.toFixed(2) || '-'}
                </dd>
              </div>
            </dl>
          </div>

          {/* Disclaimer */}
          <div className="bg-amber-50 rounded-xl p-4 border border-amber-200">
            <h4 className="font-medium text-amber-800 mb-2">ご注意</h4>
            <p className="text-xs text-amber-700">
              本情報は投資助言を目的としたものではありません。
              投資判断は自己責任で行ってください。
              データの正確性は保証されません。
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
