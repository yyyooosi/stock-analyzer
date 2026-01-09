'use client';

import { useState } from 'react';
import { ScreeningCriteria } from '@/types/stock';

interface ScreenerFormProps {
  onSubmit: (criteria: ScreeningCriteria) => void;
  loading?: boolean;
}

export function ScreenerForm({ onSubmit, loading }: ScreenerFormProps) {
  const [criteria, setCriteria] = useState<ScreeningCriteria>({});
  const [activeTab, setActiveTab] = useState<'fundamental' | 'financial' | 'dividend' | 'technical' | 'other'>('fundamental');

  const handleChange = (field: keyof ScreeningCriteria, value: number | boolean | string[] | undefined) => {
    setCriteria((prev) => ({
      ...prev,
      [field]: value === '' ? undefined : value,
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(criteria);
  };

  const handleReset = () => {
    setCriteria({});
  };

  const tabs = [
    { id: 'fundamental', label: 'ファンダメンタル' },
    { id: 'financial', label: '財務健全性' },
    { id: 'dividend', label: '配当' },
    { id: 'technical', label: 'テクニカル' },
    { id: 'other', label: 'その他' },
  ] as const;

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow p-6">
      {/* Tabs */}
      <div className="flex flex-wrap gap-2 mb-6 border-b">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              activeTab === tab.id
                ? 'text-primary-600 border-b-2 border-primary-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Fundamental */}
      {activeTab === 'fundamental' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              PER (最小)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 5"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.perMin || ''}
              onChange={(e) => handleChange('perMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              PER (最大)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 25"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.perMax || ''}
              onChange={(e) => handleChange('perMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              PBR (最大)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 3"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.pbrMax || ''}
              onChange={(e) => handleChange('pbrMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              PEG (最大)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 1.5"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.pegMax || ''}
              onChange={(e) => handleChange('pegMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              ROE (最小 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 15"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.roeMin || ''}
              onChange={(e) => handleChange('roeMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              EPS成長率 (最小 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 10"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.epsGrowthMin || ''}
              onChange={(e) => handleChange('epsGrowthMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              売上成長率 (最小 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 10"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.revenueGrowthMin || ''}
              onChange={(e) => handleChange('revenueGrowthMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              営業利益率 (最小 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 15"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.operatingMarginMin || ''}
              onChange={(e) => handleChange('operatingMarginMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
        </div>
      )}

      {/* Financial Health */}
      {activeTab === 'financial' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              自己資本比率 (最小 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 40"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.equityRatioMin || ''}
              onChange={(e) => handleChange('equityRatioMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              流動比率 (最小)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 1.5"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.currentRatioMin || ''}
              onChange={(e) => handleChange('currentRatioMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              有利子負債比率 (最大)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 1.0"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.debtToEquityMax || ''}
              onChange={(e) => handleChange('debtToEquityMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="operatingCfPositive"
              className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
              checked={criteria.operatingCfPositive || false}
              onChange={(e) => handleChange('operatingCfPositive', e.target.checked)}
            />
            <label htmlFor="operatingCfPositive" className="text-sm font-medium text-gray-700">
              営業CFがプラスのみ
            </label>
          </div>
        </div>
      )}

      {/* Dividend */}
      {activeTab === 'dividend' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              配当利回り (最小 %)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 2"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.dividendYieldMin || ''}
              onChange={(e) => handleChange('dividendYieldMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              配当利回り (最大 %)
            </label>
            <input
              type="number"
              step="0.1"
              placeholder="例: 6"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.dividendYieldMax || ''}
              onChange={(e) => handleChange('dividendYieldMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              配当性向 (最大 %)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 70"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.payoutRatioMax || ''}
              onChange={(e) => handleChange('payoutRatioMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
        </div>
      )}

      {/* Technical */}
      {activeTab === 'technical' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="aboveSma50"
              className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
              checked={criteria.aboveSma50 || false}
              onChange={(e) => handleChange('aboveSma50', e.target.checked)}
            />
            <label htmlFor="aboveSma50" className="text-sm font-medium text-gray-700">
              株価 &gt; 50日移動平均
            </label>
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="aboveSma200"
              className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
              checked={criteria.aboveSma200 || false}
              onChange={(e) => handleChange('aboveSma200', e.target.checked)}
            />
            <label htmlFor="aboveSma200" className="text-sm font-medium text-gray-700">
              株価 &gt; 200日移動平均
            </label>
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="macdBullish"
              className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
              checked={criteria.macdBullish || false}
              onChange={(e) => handleChange('macdBullish', e.target.checked)}
            />
            <label htmlFor="macdBullish" className="text-sm font-medium text-gray-700">
              MACD上昇トレンド
            </label>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              RSI (最小)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 30"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.rsiMin || ''}
              onChange={(e) => handleChange('rsiMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              RSI (最大)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 70"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.rsiMax || ''}
              onChange={(e) => handleChange('rsiMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
        </div>
      )}

      {/* Other */}
      {activeTab === 'other' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              時価総額 (最小 億ドル)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 100"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.marketCapMin || ''}
              onChange={(e) => handleChange('marketCapMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              時価総額 (最大 億ドル)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 10000"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.marketCapMax || ''}
              onChange={(e) => handleChange('marketCapMax', parseFloat(e.target.value) || undefined)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              総合スコア (最小)
            </label>
            <input
              type="number"
              step="1"
              placeholder="例: 60"
              className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              value={criteria.totalScoreMin || ''}
              onChange={(e) => handleChange('totalScoreMin', parseFloat(e.target.value) || undefined)}
            />
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="flex justify-end gap-3 mt-6 pt-4 border-t">
        <button
          type="button"
          onClick={handleReset}
          className="px-4 py-2 text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors"
        >
          リセット
        </button>
        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
        >
          {loading ? '検索中...' : 'スクリーニング実行'}
        </button>
      </div>
    </form>
  );
}
