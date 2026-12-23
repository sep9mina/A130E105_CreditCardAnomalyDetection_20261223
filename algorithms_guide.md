# 10 種異常偵測分類演算法精簡說明與程式碼

> 搭配實驗：30 組模型分析（10 種分類演算法 × 3 種資料處理方式：`Original`、`SMOTE`、`ADASYN`）  
> 資料集：`creditcard.csv`（284,807 筆，極度不平衡）

---

## 1. LogisticRegression（邏輯斯迴歸）
- **原理**：以線性組合搭配 Sigmoid 函數輸出異常機率（$0 \sim 1$）。
- **優缺點**：訓練極快、可解釋性高；但對非線性邊界表現有限，對 `SMOTE`/`ADASYN` 產生的邊界雜訊敏感，易導致 F1 下降。
```python
from sklearn.linear_model import LogisticRegression
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train, y_train)
```

---

## 2. GaussianNB（高斯貝氏分類器）
- **原理**：假設各特徵條件獨立且服從常態（高斯）分布，透過貝氏定理計算後驗機率。
- **優缺點**：速度極快、不需調參；但特徵常態假設與真實交易分布不符，導致誤報率（FP）偏高、F1 較低。
```python
from sklearn.naive_bayes import GaussianNB
model = GaussianNB()
model.fit(X_train, y_train)
```

---

## 3. BernoulliNB（伯努利貝氏分類器）
- **原理**：假設特徵為二元分布（$0$ 或 $1$），預設會以閾值（`0.0`）對連續特徵進行二值化處理。
- **優缺點**：計算快，在原始標準化資料上有不錯的基準表現；但在 `ADASYN` 等過採樣資料上易失真。
```python
from sklearn.naive_bayes import BernoulliNB
model = BernoulliNB()
model.fit(X_train, y_train)
```

---

## 4. LDA（線性判別分析）
- **原理**：尋找最佳線性投影方向，最大化類別間變異數並最小化類別內變異數。
- **優缺點**：兼具降維與分類效果、執行快速；但同樣假設各類別共變異數相同，受不平衡與過採樣雜訊影響較大。
```python
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
model = LinearDiscriminantAnalysis()
model.fit(X_train, y_train)
```

---

## 5. DecisionTree（決策樹）
- **原理**：依據資訊增益或 Gini 不純度遞迴切分特徵空間，形成樹狀規則。
- **優缺點**：不需特徵縮放、能捕捉非線性關係且易於視覺化；但單棵樹容易對少數類過擬合，限制 `max_depth` 可降低風險。
```python
from sklearn.tree import DecisionTreeClassifier
model = DecisionTreeClassifier(max_depth=12, random_state=42)
model.fit(X_train, y_train)
```

---

## 6. RandomForest（隨機森林）
- **原理**：Bagging 集成學習，平行訓練多棵決策樹（隨機抽樣資料與特徵），以多數決預測。
- **優缺點**：抗雜訊與泛化能力強，在本次實驗 `Original` 與 `SMOTE` 中皆有極佳的 F1 與 PR-AUC；但訓練時間較長。
```python
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(
    n_estimators=100, max_depth=16, n_jobs=-1, random_state=42
)
model.fit(X_train, y_train)
```

---

## 7. ExtraTrees（極端隨機樹）
- **原理**：與隨機森林類似，但在節點切分時改採**隨機挑選閾值**，進一步增加樹與樹之間的差異性。
- **優缺點**：訓練速度明顯快於隨機森林，且方差更低，在本次實驗 `Original` 資料上拿下最高 F1（`0.8852`）與 PR-AUC（`0.8718`）。
```python
from sklearn.ensemble import ExtraTreesClassifier
model = ExtraTreesClassifier(
    n_estimators=100, max_depth=16, n_jobs=-1, random_state=42
)
model.fit(X_train, y_train)
```

---

## 8. HistGradientBoosting（直方圖梯度提升樹）
- **原理**：Gradient Boosting 的加速版，將連續特徵離散化為直方圖分箱（bins）後依序修正殘差。
- **優缺點**：比傳統 GBDT 快非常多且記憶體消耗低，能有效處理大規模資料與非線性特徵。
```python
from sklearn.ensemble import HistGradientBoostingClassifier
model = HistGradientBoostingClassifier(
    max_iter=100, max_depth=10, random_state=42
)
model.fit(X_train, y_train)
```

---

## 9. AdaBoost（自適應提升法）
- **原理**：依序訓練弱分類器，每次迭代提高上一輪分錯樣本的權重，最後加權組合所有模型。
- **優缺點**：在原始資料上表現穩定；但在 `SMOTE` / `ADASYN` 上因過度關注難分類的合成雜訊，耗時最長且精確率易驟降。
```python
from sklearn.ensemble import AdaBoostClassifier
model = AdaBoostClassifier(n_estimators=50, random_state=42)
model.fit(X_train, y_train)
```

---

## 10. MLPClassifier（多層感知器類神經網路）
- **原理**：包含輸入層、雙隱藏層（64、32 神經元）與輸出層的前饋神經網路，透過反向傳播更新權重。
- **優缺點**：具備強大的非線性擬合能力，在三種採樣方式（尤其 `Original` 與 `ADASYN`）下都維持穩定的 F1 與 PR-AUC 表現。
```python
from sklearn.neural_network import MLPClassifier
model = MLPClassifier(
    hidden_layer_sizes=(64, 32), max_iter=30, early_stopping=True, random_state=42
)
model.fit(X_train, y_train)
```