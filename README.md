# 米国株スクリーニングツール

精度の高いファンダメンタル × テクニカル条件を用いて、「本当に買う価値のある米国株」を自動抽出・可視化するWebアプリケーション。

## 機能

### スコアリングシステム

各銘柄は以下のカテゴリで100点満点でスコアリングされます：

| カテゴリ | 配点 | 評価指標 |
|---------|------|----------|
| 成長性 | 30% | EPS成長率、売上高成長率、営業利益率 |
| 割安性 | 25% | PER、PEG、PBR、EV/EBITDA |
| 財務健全性 | 20% | ROE、流動比率、有利子負債比率、ROIC |
| 配当 | 10% | 配当利回り、配当性向 |
| テクニカル | 15% | 移動平均、RSI、MACD |

### ページ構成

- **ダッシュボード** (`/`) - 市場概況、注目銘柄TOP10、戦略別ショートカット
- **スクリーニング** (`/screener`) - 詳細な条件指定によるスクリーニング
- **結果一覧** (`/results`) - スクリーニング結果のテーブル表示
- **銘柄詳細** (`/stocks/{ticker}`) - 企業概要、財務データ、スコア詳細

### スクリーニング条件

#### ファンダメンタル
- PER / PBR / PEG
- ROE / EPS成長率 / 売上高成長率
- 営業利益率

#### 財務健全性
- 自己資本比率
- 流動比率
- 有利子負債比率
- 営業CF

#### 配当
- 配当利回り
- 連続増配年数
- 配当性向

#### テクニカル
- 50日 / 200日移動平均
- RSI
- MACD

## 技術スタック

### Backend
- **Python 3.11+**
- **FastAPI** - Web APIフレームワーク
- **SQLAlchemy 2.0** - ORM
- **PostgreSQL** - データベース
- **httpx** - 非同期HTTPクライアント

### Frontend
- **Next.js 14** - Reactフレームワーク
- **TypeScript** - 型安全なJavaScript
- **Tailwind CSS** - CSSフレームワーク
- **Recharts** - チャートライブラリ
- **Lucide React** - アイコン

## セットアップ

### 前提条件

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+

### Backend

```bash
cd backend

# 仮想環境の作成
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係のインストール
pip install -r requirements.txt

# 環境変数の設定
cp .env.example .env
# .envファイルを編集してAPIキーを設定

# サーバー起動
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# 依存関係のインストール
npm install

# 開発サーバー起動
npm run dev
```

### APIキーの取得

以下のいずれかのAPIキーを取得して `.env` ファイルに設定してください：

- **Financial Modeling Prep** (https://financialmodelingprep.com/)
  - 無料プラン: 250リクエスト/日
- **Alpha Vantage** (https://www.alphavantage.co/)
  - 無料プラン: 5リクエスト/分、500リクエスト/日
- **Polygon.io** (https://polygon.io/)
  - 無料プラン: 5リクエスト/分

APIキーが未設定の場合は、モックデータを使用してデモ動作します。

## API エンドポイント

| エンドポイント | メソッド | 説明 |
|----------------|----------|------|
| `/api/v1/dashboard` | GET | ダッシュボード情報 |
| `/api/v1/screener` | POST | カスタムスクリーニング |
| `/api/v1/screener/presets/{preset}` | GET | プリセットスクリーニング |
| `/api/v1/stocks/{ticker}` | GET | 銘柄詳細 |
| `/api/v1/stocks/{ticker}/history` | GET | 株価履歴 |
| `/api/v1/sectors` | GET | セクター一覧 |

## 免責事項

- 本ツールは投資助言を目的としたものではありません
- 投資判断は自己責任で行ってください
- データの正確性は保証されません
- 実際の投資の前に、必ず複数の情報源を確認してください

## ライセンス

MIT License
