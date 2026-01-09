'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react';
import { ScoreBar } from '@/components/ScoreBar';
import { ScreeningResultItem } from '@/types/stock';

// Mock results
const mockResults: ScreeningResultItem[] = [
  { ticker: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology', price: 485.5, marketCap: 1200000000000, peRatio: 65.2, pegRatio: 0.9, roe: 55, epsGrowth: 40, dividendYield: 0.04, totalScore: 85, growthScore: 95, valueScore: 45, qualityScore: 78, dividendScore: 30, technicalScore: 90 },
  { ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology', price: 185.5, marketCap: 3000000000000, peRatio: 28.5, pegRatio: 2.1, roe: 45, epsGrowth: 12, dividendYield: 0.5, totalScore: 78, growthScore: 75, valueScore: 60, qualityScore: 85, dividendScore: 45, technicalScore: 80 },
  { ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology', price: 378.2, marketCap: 2800000000000, peRatio: 35.2, pegRatio: 2.4, roe: 38, epsGrowth: 15, dividendYield: 0.8, totalScore: 76, growthScore: 80, valueScore: 55, qualityScore: 82, dividendScore: 50, technicalScore: 75 },
  { ticker: 'V', name: 'Visa Inc.', sector: 'Financial Services', price: 268.7, marketCap: 540000000000, peRatio: 30.8, pegRatio: 1.6, roe: 42, epsGrowth: 18, dividendYield: 0.8, totalScore: 74, growthScore: 72, valueScore: 58, qualityScore: 80, dividendScore: 48, technicalScore: 78 },
  { ticker: 'JNJ', name: 'Johnson & Johnson', sector: 'Healthcare', price: 157.9, marketCap: 380000000000, peRatio: 15.2, pegRatio: 2.8, roe: 22, epsGrowth: 5, dividendYield: 2.9, totalScore: 72, growthScore: 45, valueScore: 75, qualityScore: 80, dividendScore: 85, technicalScore: 65 },
  { ticker: 'JPM', name: 'JPMorgan Chase & Co.', sector: 'Financial Services', price: 182.4, marketCap: 520000000000, peRatio: 11.5, pegRatio: 1.9, roe: 15, epsGrowth: 8, dividendYield: 2.5, totalScore: 68, growthScore: 55, valueScore: 78, qualityScore: 70, dividendScore: 75, technicalScore: 60 },
  { ticker: 'KO', name: 'The Coca-Cola Company', sector: 'Consumer Defensive', price: 60.8, marketCap: 260000000000, peRatio: 24.5, pegRatio: 3.5, roe: 42, epsGrowth: 3, dividendYield: 3.0, totalScore: 65, growthScore: 35, valueScore: 55, qualityScore: 75, dividendScore: 85, technicalScore: 55 },
  { ticker: 'PG', name: 'Procter & Gamble Co.', sector: 'Consumer Defensive', price: 161.2, marketCap: 380000000000, peRatio: 26.4, pegRatio: 3.1, roe: 32, epsGrowth: 4, dividendYield: 2.4, totalScore: 67, growthScore: 40, valueScore: 52, qualityScore: 78, dividendScore: 80, technicalScore: 60 },
];

type SortKey = 'totalScore' | 'peRatio' | 'roe' | 'dividendYield' | 'marketCap';
type SortOrder = 'asc' | 'desc';

export default function ResultsPage() {
  const [results, setResults] = useState<ScreeningResultItem[]>(mockResults);
  const [sortKey, setSortKey] = useState<SortKey>('totalScore');
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc');
  const [filterSector, setFilterSector] = useState<string>('');

  const sectors = Array.from(new Set(results.map((r) => r.sector).filter(Boolean)));

  const sortedResults = [...results]
    .filter((r) => !filterSector || r.sector === filterSector)
    .sort((a, b) => {
      const aVal = a[sortKey] || 0;
      const bVal = b[sortKey] || 0;
      return sortOrder === 'asc' ? Number(aVal) - Number(bVal) : Number(bVal) - Number(aVal);
    });

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortKey(key);
      setSortOrder('desc');
    }
  };

  const SortIcon = ({ column }: { column: SortKey }) => {
    if (sortKey !== column) return <ArrowUpDown size={14} className="text-gray-400" />;
    return sortOrder === 'asc' ? (
      <ArrowUp size={14} className="text-primary-600" />
    ) : (
      <ArrowDown size={14} className="text-primary-600" />
    );
  };

  const formatMarketCap = (cap?: number) => {
    if (!cap) return '-';
    if (cap >= 1e12) return `$${(cap / 1e12).toFixed(2)}T`;
    if (cap >= 1e9) return `$${(cap / 1e9).toFixed(1)}B`;
    return `$${(cap / 1e6).toFixed(1)}M`;
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">スクリーニング結果一覧</h1>
        <p className="text-gray-600 mt-2">
          {sortedResults.length}件の銘柄が見つかりました
        </p>
      </div>

      {/* Filters */}
      <div className="mb-6 flex flex-wrap gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            セクター
          </label>
          <select
            value={filterSector}
            onChange={(e) => setFilterSector(e.target.value)}
            className="px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="">すべて</option>
            {sectors.map((sector) => (
              <option key={sector} value={sector}>
                {sector}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  銘柄
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  セクター
                </th>
                <th
                  className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('marketCap')}
                >
                  <div className="flex items-center justify-end gap-1">
                    時価総額 <SortIcon column="marketCap" />
                  </div>
                </th>
                <th
                  className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('peRatio')}
                >
                  <div className="flex items-center justify-end gap-1">
                    PER <SortIcon column="peRatio" />
                  </div>
                </th>
                <th
                  className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('roe')}
                >
                  <div className="flex items-center justify-end gap-1">
                    ROE <SortIcon column="roe" />
                  </div>
                </th>
                <th
                  className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('dividendYield')}
                >
                  <div className="flex items-center justify-end gap-1">
                    配当利回り <SortIcon column="dividendYield" />
                  </div>
                </th>
                <th
                  className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('totalScore')}
                >
                  <div className="flex items-center justify-center gap-1">
                    スコア <SortIcon column="totalScore" />
                  </div>
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {sortedResults.map((stock) => (
                <tr
                  key={stock.ticker}
                  className="hover:bg-gray-50 transition-colors"
                >
                  <td className="px-4 py-4 whitespace-nowrap">
                    <Link
                      href={`/stocks/${stock.ticker}`}
                      className="flex items-center"
                    >
                      <div>
                        <div className="text-sm font-bold text-primary-600 hover:underline">
                          {stock.ticker}
                        </div>
                        <div className="text-xs text-gray-500 max-w-[150px] truncate">
                          {stock.name}
                        </div>
                      </div>
                    </Link>
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap">
                    <span className="px-2 py-1 text-xs bg-gray-100 rounded">
                      {stock.sector || '-'}
                    </span>
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap text-right text-sm">
                    {formatMarketCap(stock.marketCap)}
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap text-right text-sm">
                    {stock.peRatio?.toFixed(1) || '-'}
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap text-right text-sm">
                    {stock.roe ? `${stock.roe.toFixed(1)}%` : '-'}
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap text-right text-sm">
                    {stock.dividendYield ? `${stock.dividendYield.toFixed(2)}%` : '-'}
                  </td>
                  <td className="px-4 py-4 whitespace-nowrap">
                    <div className="flex items-center justify-center gap-2">
                      <span className="text-sm font-bold w-8">
                        {stock.totalScore?.toFixed(0) || '-'}
                      </span>
                      <div className="w-20">
                        <ScoreBar
                          score={stock.totalScore || 0}
                          size="sm"
                          showValue={false}
                        />
                      </div>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
