# -*- coding: utf-8 -*-
"""
信用卡詐欺／異常偵測模型分析（30 組演算法比較）
10 種分類演算法 × 3 種資料處理方式（Original 原始、SMOTE、ADASYN）= 30 組模型

執行環境：Windows PowerShell
工作目錄：D:\A130E105_AGY（需包含 creditcard.csv）
"""

import os
import time
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
)

# 10 種分類演算法（皆內建於 scikit-learn，涵蓋線性、機率、判別、樹狀、裝袋、提升、類神經）
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB, BernoulliNB
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    AdaBoostClassifier,
)
from sklearn.neural_network import MLPClassifier

from imblearn.over_sampling import SMOTE, ADASYN


def find_csv_file():
    """自動尋找目錄下的 creditcard.csv，若無則取第一個 .csv 檔"""
    if os.path.exists("creditcard.csv"):
        return "creditcard.csv"
    csv_files = [f for f in os.listdir(".") if f.lower().endswith(".csv") and "results" not in f.lower()]
    if not csv_files:
        raise FileNotFoundError("目前目錄下找不到任何 CSV 資料集檔案，請確認 creditcard.csv 位於 D:\A130E105_AGY。")
    return csv_files[0]


def get_models(random_state=42):
    """回傳 10 種分類演算法字典"""
    return {
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=random_state),
        "GaussianNB": GaussianNB(),
        "BernoulliNB": BernoulliNB(),
        "LDA": LinearDiscriminantAnalysis(),
        "DecisionTree": DecisionTreeClassifier(max_depth=12, random_state=random_state),
        "RandomForest": RandomForestClassifier(
            n_estimators=100, max_depth=16, n_jobs=-1, random_state=random_state
        ),
        "ExtraTrees": ExtraTreesClassifier(
            n_estimators=100, max_depth=16, n_jobs=-1, random_state=random_state
        ),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=100, max_depth=10, random_state=random_state
        ),
        "AdaBoost": AdaBoostClassifier(n_estimators=50, random_state=random_state),
        "MLPClassifier": MLPClassifier(
            hidden_layer_sizes=(64, 32), max_iter=30, early_stopping=True, random_state=random_state
        ),
    }


def evaluate_model(model, X_tr, y_tr, X_te, y_te):
    """訓練並評估單一模型，回傳效能指標與耗時"""
    t0 = time.time()
    model.fit(X_tr, y_tr)
    train_time = time.time() - t0

    y_pred = model.predict(X_te)
    if hasattr(model, "predict_proba"):
        y_score = model.predict_proba(X_te)[:, 1]
    elif hasattr(model, "decision_function"):
        y_score = model.decision_function(X_te)
    else:
        y_score = y_pred

    tn, fp, fn, tp = confusion_matrix(y_te, y_pred).ravel()

    return {
        "Accuracy": round(accuracy_score(y_te, y_pred), 6),
        "Precision": round(precision_score(y_te, y_pred, zero_division=0), 6),
        "Recall": round(recall_score(y_te, y_pred, zero_division=0), 6),
        "F1": round(f1_score(y_te, y_pred, zero_division=0), 6),
        "ROC_AUC": round(roc_auc_score(y_te, y_score), 6),
        "PR_AUC": round(average_precision_score(y_te, y_score), 6),
        "TP": int(tp),
        "FP": int(fp),
        "FN": int(fn),
        "TN": int(tn),
        "Train_Time_s": round(train_time, 2),
    }


def save_chart(df, output_png="comparison_30_models.png"):
    """繪製 30 組模型 F1-Score 與 PR-AUC 比較圖"""
    plt.rcParams["axes.unicode_minus"] = False
    try:
        plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "DejaVu Sans"]
    except Exception:
        pass

    fig, axes = plt.subplots(1, 2, figsize=(16, 7), sharey=True)
    sampling_order = ["Original", "SMOTE", "ADASYN"]
    colors = {"Original": "#2B6CB0", "SMOTE": "#D97706", "ADASYN": "#059669"}

    algos = list(df["Algorithm"].unique())
    y_pos = np.arange(len(algos))
    bar_h = 0.25

    for idx, samp in enumerate(sampling_order):
        sub = df[df["Sampling"] == samp].set_index("Algorithm").reindex(algos)
        offset = (idx - 1) * bar_h
        axes[0].barh(y_pos + offset, sub["F1"], height=bar_h, label=samp, color=colors[samp])
        axes[1].barh(y_pos + offset, sub["PR_AUC"], height=bar_h, label=samp, color=colors[samp])

    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(algos, fontsize=10)
    axes[0].set_xlabel("F1-Score")
    axes[0].set_title("F1-Score Comparison (Original vs SMOTE vs ADASYN)")
    axes[0].grid(axis="x", linestyle="--", alpha=0.5)
    axes[0].legend()

    axes[1].set_xlabel("PR-AUC (Average Precision)")
    axes[1].set_title("PR-AUC Comparison (Original vs SMOTE vs ADASYN)")
    axes[1].grid(axis="x", linestyle="--", alpha=0.5)
    axes[1].legend()

    plt.suptitle("30 Models Anomaly Detection Performance (creditcard.csv)", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_png, dpi=150)
    plt.close()


def save_markdown_report(df, csv_name, shape, class_counts, out_md="summary_30_models.md"):
    """輸出 Markdown 結果摘要報告"""
    best_f1 = df.loc[df["F1"].idxmax()]
    best_pr = df.loc[df["PR_AUC"].idxmax()]
    best_rec = df.loc[df["Recall"].idxmax()]

    lines = [
        "# 異常偵測模型分析報告（30 組演算法比較）",
        "",
        f"- **資料集**：`{csv_name}`（共 `{shape[0]:,}` 筆資料、`{shape[1]}` 個欄位）",
        f"- **類別分布**：正常 (0) = `{class_counts.get(0, 0):,}` 筆；異常 (1) = `{class_counts.get(1, 0):,}` 筆",
        "- **切分方式**：分層抽樣 80% 訓練集 / 20% 測試集（`stratify=y, random_state=42`）",
        "- **防資料洩漏**：先切分並標準化 `Time` 與 `Amount`，僅對**訓練集**進行 SMOTE / ADASYN 過採樣，測試集維持原始真實分布",
        "",
        "## 最佳模型摘要",
        "",
        f"- **最佳 F1-Score**：`{best_f1['Algorithm']} ({best_f1['Sampling']})` — F1 = `{best_f1['F1']}`, PR-AUC = `{best_f1['PR_AUC']}`, Recall = `{best_f1['Recall']}`",
        f"- **最佳 PR-AUC**：`{best_pr['Algorithm']} ({best_pr['Sampling']})` — PR-AUC = `{best_pr['PR_AUC']}`, F1 = `{best_pr['F1']}`, Precision = `{best_pr['Precision']}`",
        f"- **最高 Recall**：`{best_rec['Algorithm']} ({best_rec['Sampling']})` — Recall = `{best_rec['Recall']}`, Precision = `{best_rec['Precision']}`, F1 = `{best_rec['F1']}`",
        "",
        "## 完整 30 組模型評估結果（依 PR-AUC 由高至低排序）",
        "",
        "| # | Sampling | Algorithm | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC | TP | FP | FN | Time(s) |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    df_sorted = df.sort_values(by=["PR_AUC", "F1"], ascending=False).reset_index(drop=True)
    for i, r in df_sorted.iterrows():
        lines.append(
            f"| {i+1} | {r['Sampling']} | {r['Algorithm']} | {r['Accuracy']:.4f} | "
            f"{r['Precision']:.4f} | {r['Recall']:.4f} | {r['F1']:.4f} | "
            f"{r['ROC_AUC']:.4f} | {r['PR_AUC']:.4f} | {int(r['TP'])} | {int(r['FP'])} | {int(r['FN'])} | {r['Train_Time_s']:.2f} |"
        )

    lines.extend([
        "",
        "## 產出檔案",
        "- `results_30_models.csv`：30 組模型完整數據表格",
        "- `comparison_30_models.png`：F1-Score 與 PR-AUC 比較長條圖",
        "- `summary_30_models.md`：本摘要報告",
    ])

    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    csv_name = find_csv_file()
    print(f"[1/4] 讀取資料集：{csv_name}")
    df_raw = pd.read_csv(csv_name)

    target_col = "Class" if "Class" in df_raw.columns else df_raw.columns[-1]
    X = df_raw.drop(columns=[target_col]).copy()
    y = df_raw[target_col].astype(int)

    class_counts = y.value_counts().to_dict()
    print(f"      資料筆數：{df_raw.shape[0]:,} | 特徵數：{X.shape[1]} | 類別分布：{class_counts}")

    # 先切分訓練集與測試集（避免資料洩漏）
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    # 標準化特徵（僅 fit 訓練集）
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print("[2/4] 準備 3 種資料處理版本（Original / SMOTE / ADASYN）...")
    t_res = time.time()
    X_smote, y_smote = SMOTE(random_state=42).fit_resample(X_train_scaled, y_train)
    print(f"      SMOTE 完成：{X_smote.shape[0]:,} 筆（耗時 {time.time() - t_res:.1f}s）")

    t_res = time.time()
    X_adasyn, y_adasyn = ADASYN(random_state=42).fit_resample(X_train_scaled, y_train)
    print(f"      ADASYN 完成：{X_adasyn.shape[0]:,} 筆（耗時 {time.time() - t_res:.1f}s）")

    datasets = [
        ("Original", X_train_scaled, y_train),
        ("SMOTE", X_smote, y_smote),
        ("ADASYN", X_adasyn, y_adasyn),
    ]

    print("[3/4] 開始訓練與評估 30 組模型（10 演算法 × 3 採樣方式）...")
    results = []
    idx = 0
    for samp_name, X_tr, y_tr in datasets:
        models = get_models(random_state=42)
        for algo_name, model in models.items():
            idx += 1
            print(f"      [{idx:02d}/30] {samp_name:8s} | {algo_name:22s} ...", end=" ", flush=True)
            metrics = evaluate_model(model, X_tr, y_tr, X_test_scaled, y_test)
            row = {"Sampling": samp_name, "Algorithm": algo_name, **metrics}
            results.append(row)
            print(f"F1={metrics['F1']:.4f} | PR-AUC={metrics['PR_AUC']:.4f} | {metrics['Train_Time_s']:.1f}s")

    res_df = pd.DataFrame(results)
    res_df.to_csv("results_30_models.csv", index=False, encoding="utf-8-sig")

    print("[4/4] 產生比較圖表與 Markdown 摘要報告...")
    save_chart(res_df, "comparison_30_models.png")
    save_markdown_report(res_df, csv_name, df_raw.shape, class_counts, "summary_30_models.md")

    print("\n=== 全部 30 組模型執行完成！ ===")
    print("已輸出：results_30_models.csv、comparison_30_models.png、summary_30_models.md")


if __name__ == "__main__":
    main()
