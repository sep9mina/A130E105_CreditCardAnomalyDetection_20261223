# -*- coding: utf-8 -*-
"""
信用卡異常偵測專案展示網站（Gradio 版）
資料來源：同目錄下的 results_30_models.csv、comparison_30_models.png、
         summary_30_models.md、algorithms_guide.md

執行方式：
  cd D:\A130E105_AGY
  py -m pip install gradio pandas
  py app.py
"""

import os
import pandas as pd
import gradio as gr

CSV_PATH = "results_30_models.csv"
IMG_PATH = "comparison_30_models.png"
SUMMARY_MD_PATH = "summary_30_models.md"
ALGO_MD_PATH = "algorithms_guide.md"


def load_results():
    """讀取 30 組模型評估結果"""
    if not os.path.exists(CSV_PATH):
        return pd.DataFrame(columns=[
            "Sampling", "Algorithm", "Accuracy", "Precision",
            "Recall", "F1", "ROC_AUC", "PR_AUC", "TP", "FP", "FN", "TN", "Train_Time_s"
        ])
    return pd.read_csv(CSV_PATH)


def load_text(path, fallback_msg):
    """讀取 Markdown 文字檔"""
    if not os.path.exists(path):
        return fallback_msg
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def get_best_summary(df):
    """產生最佳模型摘要文字"""
    if df.empty:
        return "目前找不到 `results_30_models.csv`，請先執行 `py anomaly_30_models.py`。"

    best_f1 = df.loc[df["F1"].idxmax()]
    best_pr = df.loc[df["PR_AUC"].idxmax()]
    best_rec = df.loc[df["Recall"].idxmax()]

    return f"""### 最佳模型亮點
- **最佳 F1-Score**：`{best_f1['Algorithm']} ({best_f1['Sampling']})` — F1 = `{best_f1['F1']:.4f}`、PR-AUC = `{best_f1['PR_AUC']:.4f}`、Recall = `{best_f1['Recall']:.4f}`
- **最佳 PR-AUC**：`{best_pr['Algorithm']} ({best_pr['Sampling']})` — PR-AUC = `{best_pr['PR_AUC']:.4f}`、F1 = `{best_pr['F1']:.4f}`、Precision = `{best_pr['Precision']:.4f}`
- **最高 Recall**：`{best_rec['Algorithm']} ({best_rec['Sampling']})` — Recall = `{best_rec['Recall']:.4f}`、Precision = `{best_rec['Precision']:.4f}`、F1 = `{best_rec['F1']:.4f}`
"""


def filter_and_sort(sampling, sort_by, ascending):
    """依據採樣方式篩選並依指定指標排序"""
    df = load_results()
    if df.empty:
        return df

    if sampling != "全部 (All)":
        df = df[df["Sampling"] == sampling].copy()

    if sort_by in df.columns:
        df = df.sort_values(by=sort_by, ascending=ascending).reset_index(drop=True)

    return df


def build_app():
    df_init = load_results()
    summary_md = load_text(SUMMARY_MD_PATH, "找不到 `summary_30_models.md`。")
    algo_md = load_text(ALGO_MD_PATH, "找不到 `algorithms_guide.md`。")
    img_val = IMG_PATH if os.path.exists(IMG_PATH) else None

    with gr.Blocks(title="信用卡異常偵測模型分析（30 組演算法）") as demo:
        gr.Markdown(
            """# 信用卡異常偵測模型分析網站
本網站使用 **Gradio** 建立，展示 `creditcard.csv` 資料集在 **10 種分類演算法 × 3 種資料處理方式（Original / SMOTE / ADASYN）** 共 **30 組模型**的實驗結果。"""
        )

        with gr.Tabs():
            with gr.TabItem("模型結果總覽"):
                gr.Markdown(get_best_summary(df_init))

                with gr.Row():
                    sampling_dd = gr.Dropdown(
                        choices=["全部 (All)", "Original", "SMOTE", "ADASYN"],
                        value="全部 (All)",
                        label="資料處理方式篩選",
                    )
                    sort_dd = gr.Dropdown(
                        choices=["PR_AUC", "F1", "Recall", "Precision", "ROC_AUC", "Accuracy", "Train_Time_s"],
                        value="PR_AUC",
                        label="排序指標",
                    )
                    asc_chk = gr.Checkbox(value=False, label="由小到大排序（升冪）")

                result_table = gr.Dataframe(
                    value=filter_and_sort("全部 (All)", "PR_AUC", False),
                    label="30 組模型評估數據",
                    interactive=False,
                )

                sampling_dd.change(
                    fn=filter_and_sort,
                    inputs=[sampling_dd, sort_dd, asc_chk],
                    outputs=result_table,
                )
                sort_dd.change(
                    fn=filter_and_sort,
                    inputs=[sampling_dd, sort_dd, asc_chk],
                    outputs=result_table,
                )
                asc_chk.change(
                    fn=filter_and_sort,
                    inputs=[sampling_dd, sort_dd, asc_chk],
                    outputs=result_table,
                )

            with gr.TabItem("比較圖表"):
                gr.Markdown("### F1-Score 與 PR-AUC 比較圖（Original vs SMOTE vs ADASYN）")
                gr.Image(value=img_val, label="comparison_30_models.png")

            with gr.TabItem("實驗摘要報告"):
                gr.Markdown(summary_md)

            with gr.TabItem("10 種演算法說明"):
                gr.Markdown(algo_md)

    return demo


if __name__ == "__main__":
    app = build_app()
    app.launch(inbrowser=True)
