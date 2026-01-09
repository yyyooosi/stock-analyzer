import type { Metadata } from 'next';
import Link from 'next/link';
import { BarChart3, Search, Home, TrendingUp } from 'lucide-react';
import './globals.css';

export const metadata: Metadata = {
  title: '米国株スクリーニングツール',
  description: '精度の高いファンダメンタル × テクニカル条件で米国株を自動抽出・可視化',
};

function Navigation() {
  return (
    <nav className="bg-white shadow-sm border-b sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link href="/" className="flex items-center gap-2">
              <BarChart3 className="h-8 w-8 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">
                Stock Analyzer
              </span>
            </Link>
          </div>
          <div className="flex items-center gap-1">
            <Link
              href="/"
              className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
            >
              <Home size={18} />
              <span className="hidden sm:inline">ダッシュボード</span>
            </Link>
            <Link
              href="/screener"
              className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
            >
              <Search size={18} />
              <span className="hidden sm:inline">スクリーニング</span>
            </Link>
            <Link
              href="/results"
              className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
            >
              <TrendingUp size={18} />
              <span className="hidden sm:inline">結果一覧</span>
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}

function Footer() {
  return (
    <footer className="bg-white border-t mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="text-center text-sm text-gray-500">
          <p className="mb-2">
            本ツールは投資助言を目的としたものではありません。投資判断は自己責任で行ってください。
          </p>
          <p>
            データ出典: Financial Modeling Prep / Alpha Vantage / Polygon.io
          </p>
        </div>
      </div>
    </footer>
  );
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ja">
      <body className="min-h-screen flex flex-col">
        <Navigation />
        <main className="flex-grow">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  );
}
