# -*- coding: utf-8 -*-
"""
信用卡異常偵測專案 API 服務（FastAPI 版）
資料來源：同目錄下的 results_30_models.csv、comparison_30_models.png、
         summary_30_models.md、algorithms_guide.md

執行方式：
  cd D:\A130E105_AGY
  py -m uvicorn api:app --reload --port 8000
或直接執行：
  py api.py
"""

import os
from typing import Optional
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse

CSV_PATH = "results_30_models.csv"
IMG_PATH = "comparison_30_models.png"
SUMMARY_MD_PATH = "summary_30_models.md"
ALGO_MD_PATH = "algorithms_guide.md"

app = FastAPI(
    title="信用卡異常偵測模型分析 API",
    description="提供 creditcard.csv 在 10 種分類演算法 × 3 種採樣方式（Original / SMOTE / ADASYN）共 30 組模型的評估結果與報告查詢。",
    version="1.0.0",
)


def load_results_df() -> pd.DataFrame:
    """讀取 30 組模型評估結果 CSV"""
    if not os.path.exists(CSV_PATH):
        raise HTTPException(
            status_code=404,
            detail=f"找不到 {CSV_PATH}，請先執行 py anomaly_30_models.py。",
        )
    return pd.read_csv(CSV_PATH)


@app.get("/")
def root():
    """API 首頁與端點清單"""
    return {
        "project": "A130E105_CreditCardAnomalyDetection_20261223",
        "message": "信用卡異常偵測 FastAPI 服務運行中",
        "docs_url": "/docs",
        "endpoints": {
            "health": "/health",
            "results": "/results?sampling=Original&sort_by=PR_AUC&ascending=false&limit=10",
            "best": "/best",
            "summary": "/summary",
            "algorithms": "/algorithms",
            "chart": "/chart",
        },
    }


@app.get("/health")
def health_check():
    """檢查服務狀態與專案檔案是否齊全"""
    return {
        "status": "ok",
        "files": {
            CSV_PATH: os.path.exists(CSV_PATH),
            IMG_PATH: os.path.exists(IMG_PATH),
            SUMMARY_MD_PATH: os.path.exists(SUMMARY_MD_PATH),
            ALGO_MD_PATH: os.path.exists(ALGO_MD_PATH),
        },
    }


@app.get("/results")
def get_results(
    sampling: Optional[str] = Query(
        default=None,
        description="篩選資料處理方式：Original、SMOTE 或 ADASYN（不填則回傳全部 30 筆）",
    ),
    sort_by: str = Query(
        default="PR_AUC",
        description="排序欄位：PR_AUC、F1、Recall、Precision、ROC_AUC、Accuracy、Train_Time_s",
    ),
    ascending: bool = Query(
        default=False,
        description="是否由小到大排序（預設 False，由高至低）",
    ),
    limit: Optional[int] = Query(
        default=None,
        ge=1,
        le=30,
        description="回傳筆數上限（1～30）",
    ),
):
    """取得 30 組模型評估結果"""
    df = load_results_df()

    if sampling:
        valid_sampling = {"Original", "SMOTE", "ADASYN"}
        if sampling not in valid_sampling:
            raise HTTPException(
                status_code=400,
                detail=f"sampling 參數錯誤，僅支援：{sorted(valid_sampling)}",
            )
        df = df[df["Sampling"] == sampling].copy()

    if sort_by not in df.columns:
        raise HTTPException(
            status_code=400,
            detail=f"sort_by 欄位不存在：{sort_by}，可用欄位：{list(df.columns)}",
        )

    df = df.sort_values(by=sort_by, ascending=ascending).reset_index(drop=True)

    if limit is not None:
        df = df.head(limit)

    return {
        "count": len(df),
        "sampling": sampling or "All",
        "sort_by": sort_by,
        "ascending": ascending,
        "data": df.to_dict(orient="records"),
    }


@app.get("/best")
def get_best_models():
    """取得 F1-Score、PR-AUC、Recall 三項指標各自的最佳模型"""
    df = load_results_df()

    best_f1 = df.loc[df["F1"].idxmax()].to_dict()
    best_pr = df.loc[df["PR_AUC"].idxmax()].to_dict()
    best_rec = df.loc[df["Recall"].idxmax()].to_dict()

    return {
        "best_F1": best_f1,
        "best_PR_AUC": best_pr,
        "best_Recall": best_rec,
    }


@app.get("/summary", response_class=PlainTextResponse)
def get_summary_md():
    """取得 summary_30_models.md 實驗摘要報告"""
    if not os.path.exists(SUMMARY_MD_PATH):
        raise HTTPException(status_code=404, detail=f"找不到 {SUMMARY_MD_PATH}")
    with open(SUMMARY_MD_PATH, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/algorithms", response_class=PlainTextResponse)
def get_algorithms_md():
    """取得 algorithms_guide.md 演算法說明文件"""
    if not os.path.exists(ALGO_MD_PATH):
        raise HTTPException(status_code=404, detail=f"找不到 {ALGO_MD_PATH}")
    with open(ALGO_MD_PATH, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/chart")
def get_chart():
    """取得 comparison_30_models.png 比較圖表"""
    if not os.path.exists(IMG_PATH):
        raise HTTPException(status_code=404, detail=f"找不到 {IMG_PATH}")
    return FileResponse(IMG_PATH, media_type="image/png", filename=IMG_PATH)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
