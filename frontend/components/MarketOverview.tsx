'use client';

import { TrendingUp, TrendingDown } from 'lucide-react';
import { MarketOverview as MarketOverviewType } from '@/types/stock';

interface MarketOverviewProps {
  data?: MarketOverviewType;
}

export function MarketOverview({ data }: MarketOverviewProps) {
  if (!data) {
    return (
      <div className="bg-white rounded-xl p-6 shadow">
        <h2 className="text-lg font-semibold mb-4">市場概況</h2>
        <p className="text-gray-500">データを読み込み中...</p>
      </div>
    );
  }

  const indices = [
    {
      name: 'S&P 500',
      price: data.sp500Price,
      change: data.sp500Change,
    },
    {
      name: 'NASDAQ',
      price: data.nasdaqPrice,
      change: data.nasdaqChange,
    },
  ];

  return (
    <div className="bg-white rounded-xl p-6 shadow">
      <h2 className="text-lg font-semibold mb-4">市場概況</h2>
      <div className="grid grid-cols-2 gap-4">
        {indices.map((index) => {
          const isPositive = (index.change || 0) >= 0;
          return (
            <div
              key={index.name}
              className="p-4 bg-gray-50 rounded-lg"
            >
              <div className="text-sm text-gray-500">{index.name}</div>
              <div className="text-2xl font-bold mt-1">
                {index.price?.toLocaleString() || '-'}
              </div>
              <div
                className={`flex items-center gap-1 mt-1 ${
                  isPositive ? 'text-green-600' : 'text-red-600'
                }`}
              >
                {isPositive ? (
                  <TrendingUp size={16} />
                ) : (
                  <TrendingDown size={16} />
                )}
                <span className="font-medium">
                  {isPositive ? '+' : ''}
                  {index.change?.toFixed(2) || 0}%
                </span>
              </div>
            </div>
          );
        })}
      </div>
      {data.updatedAt && (
        <p className="text-xs text-gray-400 mt-4 text-right">
          更新: {new Date(data.updatedAt).toLocaleString('ja-JP')}
        </p>
      )}
    </div>
  );
}
