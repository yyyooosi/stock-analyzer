'use client';

import Link from 'next/link';
import { ScoreBar } from './ScoreBar';
import { ScreeningResultItem, TopStockItem } from '@/types/stock';

interface StockCardProps {
  stock: ScreeningResultItem | TopStockItem;
  variant?: 'default' | 'compact' | 'featured';
}

export function StockCard({ stock, variant = 'default' }: StockCardProps) {
  const totalScore = stock.totalScore || 0;
  const isTopStock = 'primaryReason' in stock;

  const formatMarketCap = (cap?: number) => {
    if (!cap) return '-';
    if (cap >= 1e12) return `$${(cap / 1e12).toFixed(2)}T`;
    if (cap >= 1e9) return `$${(cap / 1e9).toFixed(1)}B`;
    if (cap >= 1e6) return `$${(cap / 1e6).toFixed(1)}M`;
    return `$${cap.toLocaleString()}`;
  };

  const formatPercent = (value?: number) => {
    if (value === undefined || value === null) return '-';
    return `${value.toFixed(2)}%`;
  };

  if (variant === 'compact') {
    return (
      <Link
        href={`/stocks/${stock.ticker}`}
        className="block p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow border border-gray-100"
      >
        <div className="flex items-center justify-between mb-2">
          <div>
            <span className="font-bold text-primary-600">{stock.ticker}</span>
            <p className="text-xs text-gray-500 truncate max-w-[120px]">
              {stock.name}
            </p>
          </div>
          <div className="text-right">
            <div className="text-lg font-semibold">{totalScore.toFixed(0)}</div>
            <div className="text-xs text-gray-500">スコア</div>
          </div>
        </div>
        <ScoreBar score={totalScore} size="sm" showValue={false} />
      </Link>
    );
  }

  if (variant === 'featured') {
    return (
      <Link
        href={`/stocks/${stock.ticker}`}
        className="block p-4 bg-gradient-to-br from-primary-50 to-blue-50 rounded-xl shadow hover:shadow-lg transition-all border border-primary-100"
      >
        <div className="flex items-start justify-between mb-3">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xl font-bold text-primary-700">
                {stock.ticker}
              </span>
              {stock.sector && (
                <span className="px-2 py-0.5 text-xs bg-primary-100 text-primary-700 rounded-full">
                  {stock.sector}
                </span>
              )}
            </div>
            <p className="text-sm text-gray-600 mt-1">{stock.name}</p>
          </div>
          <div className="text-center bg-white px-3 py-2 rounded-lg shadow-sm">
            <div className="text-2xl font-bold text-primary-600">
              {totalScore.toFixed(0)}
            </div>
            <div className="text-xs text-gray-500">総合スコア</div>
          </div>
        </div>

        {isTopStock && (stock as TopStockItem).primaryReason && (
          <div className="mb-3 p-2 bg-white/60 rounded-lg">
            <span className="text-xs text-gray-500">注目ポイント:</span>
            <span className="text-sm font-medium ml-1">
              {(stock as TopStockItem).primaryReason}
            </span>
          </div>
        )}

        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-600">
            株価: ${stock.price?.toFixed(2) || '-'}
          </span>
          <span className="text-gray-600">
            時価総額: {formatMarketCap((stock as ScreeningResultItem).marketCap)}
          </span>
        </div>
      </Link>
    );
  }

  // Default variant
  return (
    <Link
      href={`/stocks/${stock.ticker}`}
      className="block p-4 bg-white rounded-lg shadow hover:shadow-md transition-shadow border border-gray-100"
    >
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-lg font-bold text-primary-600">
              {stock.ticker}
            </span>
            {stock.sector && (
              <span className="px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded">
                {stock.sector}
              </span>
            )}
          </div>
          <p className="text-sm text-gray-500 truncate max-w-[200px]">
            {stock.name}
          </p>
        </div>
        <div className="text-right">
          <div className="text-xl font-bold">{totalScore.toFixed(0)}</div>
          <div className="text-xs text-gray-500">スコア</div>
        </div>
      </div>

      <ScoreBar score={totalScore} size="sm" showValue={false} />

      {'peRatio' in stock && (
        <div className="mt-3 grid grid-cols-3 gap-2 text-xs">
          <div>
            <span className="text-gray-500">PER</span>
            <div className="font-medium">
              {(stock as ScreeningResultItem).peRatio?.toFixed(1) || '-'}
            </div>
          </div>
          <div>
            <span className="text-gray-500">ROE</span>
            <div className="font-medium">
              {formatPercent((stock as ScreeningResultItem).roe)}
            </div>
          </div>
          <div>
            <span className="text-gray-500">配当</span>
            <div className="font-medium">
              {formatPercent((stock as ScreeningResultItem).dividendYield)}
            </div>
          </div>
        </div>
      )}
    </Link>
  );
}
