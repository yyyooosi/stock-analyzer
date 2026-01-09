'use client';

import { useState, useEffect, Suspense } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { Filter, TrendingUp, DollarSign, PieChart, Shield } from 'lucide-react';
import { ScreenerForm } from '@/components/ScreenerForm';
import { StockCard } from '@/components/StockCard';
import { ScreeningCriteria, ScreeningResultItem } from '@/types/stock';

// プリセット条件
const PRESETS: Record<string, { name: string; icon: React.ElementType; criteria: ScreeningCriteria }> = {
  growth: {
    name: '成長株',
    icon: TrendingUp,
    criteria: {
      epsGrowthMin: 15,
      revenueGrowthMin: 10,
      roeMin: 15,
      pegMax: 2.0,
      aboveSma50: true,
    },
  },
  value: {
    name: '割安株',
    icon: DollarSign,
    criteria: {
      perMax: 15,
      pbrMax: 2.0,
      pegMax: 1.0,
      roeMin: 10,
      currentRatioMin: 1.5,
    },
  },
  dividend: {
    name: '高配当株',
    icon: PieChart,
    criteria: {
      dividendYieldMin: 3.0,
      payoutRatioMax: 70,
      roeMin: 10,
      debtToEquityMax: 1.0,
    },
  },
  quality: {
    name: '財務健全株',
    icon: Shield,
    criteria: {
      roeMin: 20,
      currentRatioMin: 1.5,
      debtToEquityMax: 0.5,
      operatingMarginMin: 15,
      operatingCfPositive: true,
    },
  },
};

// Mock results
const mockResults: ScreeningResultItem[] = [
  { ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology', price: 185.5, marketCap: 3000000000000, peRatio: 28.5, pegRatio: 2.1, roe: 45, epsGrowth: 12, dividendYield: 0.5, totalScore: 78, growthScore: 75, valueScore: 60, qualityScore: 85, dividendScore: 45, technicalScore: 80 },
  { ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology', price: 378.2, marketCap: 2800000000000, peRatio: 35.2, pegRatio: 2.4, roe: 38, epsGrowth: 15, dividendYield: 0.8, totalScore: 76, growthScore: 80, valueScore: 55, qualityScore: 82, dividendScore: 50, technicalScore: 75 },
  { ticker: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology', price: 485.5, marketCap: 1200000000000, peRatio: 65.2, pegRatio: 0.9, roe: 55, epsGrowth: 40, dividendYield: 0.04, totalScore: 85, growthScore: 95, valueScore: 45, qualityScore: 78, dividendScore: 30, technicalScore: 90 },
  { ticker: 'JNJ', name: 'Johnson & Johnson', sector: 'Healthcare', price: 157.9, marketCap: 380000000000, peRatio: 15.2, pegRatio: 2.8, roe: 22, epsGrowth: 5, dividendYield: 2.9, totalScore: 72, growthScore: 45, valueScore: 75, qualityScore: 80, dividendScore: 85, technicalScore: 65 },
  { ticker: 'JPM', name: 'JPMorgan Chase & Co.', sector: 'Financial Services', price: 182.4, marketCap: 520000000000, peRatio: 11.5, pegRatio: 1.9, roe: 15, epsGrowth: 8, dividendYield: 2.5, totalScore: 68, growthScore: 55, valueScore: 78, qualityScore: 70, dividendScore: 75, technicalScore: 60 },
];

function ScreenerContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const presetParam = searchParams.get('preset');

  const [results, setResults] = useState<ScreeningResultItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [activePreset, setActivePreset] = useState<string | null>(presetParam);

  // プリセットが指定された場合は自動検索
  useEffect(() => {
    if (presetParam && PRESETS[presetParam]) {
      handlePresetSearch(presetParam);
    }
  }, [presetParam]);

  const handleSearch = async (criteria: ScreeningCriteria) => {
    setLoading(true);
    setActivePreset(null);

    try {
      // Try API first
      const response = await fetch('/api/v1/screener', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(criteria),
      });

      if (response.ok) {
        const data = await response.json();
        setResults(data.results || []);
      } else {
        // Use mock data
        setResults(mockResults);
      }
    } catch {
      // Use mock data on error
      setResults(mockResults);
    } finally {
      setLoading(false);
      setSearched(true);
    }
  };

  const handlePresetSearch = async (presetId: string) => {
    setLoading(true);
    setActivePreset(presetId);

    try {
      const response = await fetch(`/api/v1/screener/presets/${presetId}`);
      if (response.ok) {
        const data = await response.json();
        setResults(data.results || []);
      } else {
        // Filter mock results based on preset
        const filtered = mockResults.filter((stock) => {
          if (presetId === 'growth') return (stock.growthScore || 0) >= 70;
          if (presetId === 'value') return (stock.valueScore || 0) >= 65;
          if (presetId === 'dividend') return (stock.dividendScore || 0) >= 60;
          if (presetId === 'quality') return (stock.qualityScore || 0) >= 75;
          return true;
        });
        setResults(filtered);
      }
    } catch {
      setResults(mockResults.slice(0, 3));
    } finally {
      setLoading(false);
      setSearched(true);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
          <Filter className="text-primary-600" />
          スクリーニング
        </h1>
        <p className="text-gray-600 mt-2">
          ファンダメンタル・テクニカル条件を指定して銘柄を絞り込み
        </p>
      </div>

      {/* Preset Buttons */}
      <div className="mb-6">
        <h3 className="text-sm font-medium text-gray-700 mb-2">
          プリセット条件
        </h3>
        <div className="flex flex-wrap gap-2">
          {Object.entries(PRESETS).map(([id, preset]) => {
            const Icon = preset.icon;
            return (
              <button
                key={id}
                onClick={() => handlePresetSearch(id)}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg border transition-colors ${
                  activePreset === id
                    ? 'bg-primary-600 text-white border-primary-600'
                    : 'bg-white text-gray-700 border-gray-200 hover:border-primary-300'
                }`}
              >
                <Icon size={16} />
                {preset.name}
              </button>
            );
          })}
        </div>
      </div>

      {/* Custom Screener Form */}
      <div className="mb-8">
        <ScreenerForm onSubmit={handleSearch} loading={loading} />
      </div>

      {/* Results */}
      {searched && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">
              検索結果
              <span className="text-gray-500 font-normal ml-2">
                ({results.length}件)
              </span>
            </h2>
            {results.length > 0 && (
              <Link
                href={`/results?data=${encodeURIComponent(JSON.stringify(results))}`}
                className="text-primary-600 hover:text-primary-700"
              >
                結果を保存
              </Link>
            )}
          </div>

          {results.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {results.map((stock) => (
                <StockCard key={stock.ticker} stock={stock} />
              ))}
            </div>
          ) : (
            <div className="text-center py-12 bg-gray-50 rounded-xl">
              <p className="text-gray-500">
                条件に一致する銘柄が見つかりませんでした
              </p>
              <p className="text-sm text-gray-400 mt-2">
                条件を緩和して再度検索してみてください
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function ScreenerPage() {
  return (
    <Suspense fallback={<div className="flex justify-center items-center min-h-screen">Loading...</div>}>
      <ScreenerContent />
    </Suspense>
  );
}
