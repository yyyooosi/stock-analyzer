"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="""
    米国株スクリーニングツールAPI

    ## 機能

    * **ダッシュボード** - 市場概況と注目銘柄
    * **スクリーニング** - 条件に基づく銘柄抽出
    * **銘柄詳細** - 企業情報、財務データ、スコア

    ## スコアリング

    各銘柄は以下のカテゴリで100点満点でスコアリングされます：

    - 成長性 (30%): EPS成長率、売上高成長率、営業利益率
    - 割安性 (25%): PER、PEG、PBR、EV/EBITDA
    - 財務健全性 (20%): ROE、流動比率、有利子負債比率、ROIC
    - 配当 (10%): 配当利回り、配当性向
    - テクニカル (15%): 移動平均、RSI、MACD
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# APIルーターを登録
app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    """ルートエンドポイント."""
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "docs": "/docs",
        "api": "/api/v1",
    }
