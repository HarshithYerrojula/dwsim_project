import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# ── paths ──────────────────────────────────────────────
DATA_PATH = 'Dataset.csv'
OUT_DIR   = './'

# ── load and clean ─────────────────────────────────────
df = pd.read_csv(DATA_PATH)
df = df.astype(float).dropna()
print(f"Dataset: {df.shape[0]} rows, {df.shape[1]} columns")

# ── features and targets ───────────────────────────────
X = df[['Feed_Temp','Feed_Pressure','Feed_Composition',
        'Num_Stages','Feed_Stage','Reflux_Ratio','Bottoms_Rate']]
y = df[['xD','xB','QC','QR']]

# ── split ──────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ── scale ──────────────────────────────────────────────
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)
joblib.dump(scaler, OUT_DIR + 'scaler.pkl')

# ── models ─────────────────────────────────────────────
models = {
    "Linear Regression": LinearRegression(),
    "Random Forest":     RandomForestRegressor(n_estimators=100, random_state=42),
    "SVM":               MultiOutputRegressor(SVR(kernel='rbf', C=10)),
    "Neural Network":    MLPRegressor(hidden_layer_sizes=(64,64),
                                      max_iter=1000, random_state=42)
}

# ── train and evaluate ─────────────────────────────────
results = {}
predictions = {}

print(f"\n{'Model':<22} {'R2':>8} {'MAE':>10} {'RMSE':>10}")
print("-" * 52)

for name, model in models.items():
    model.fit(X_train_s, y_train)
    y_pred = model.predict(X_test_s)

    r2   = r2_score(y_test, y_pred)
    mae  = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    results[name]     = {"R2": r2, "MAE": mae, "RMSE": rmse}
    predictions[name] = y_pred

    print(f"{name:<22} {r2:>8.4f} {mae:>10.4f} {rmse:>10.4f}")

# ── best model ─────────────────────────────────────────
best_name  = max(results, key=lambda k: results[k]['R2'])
best_model = models[best_name]
best_pred  = predictions[best_name]

print(f"\nBest model: {best_name}  R2={results[best_name]['R2']:.4f}")
joblib.dump(best_model, OUT_DIR + 'surrogate_model.pkl')

# ── per-output metrics ─────────────────────────
targets = ['xD','xB','QC','QR']
print(f"\nPer-output R2 ({best_name}):")
for i, t in enumerate(targets):
    r2i = r2_score(y_test.iloc[:,i], best_pred[:,i])
    print(f"  {t}: R2={r2i:.4f}")

# ── plot 1 ─────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(12, 10))
for i, (ax, t) in enumerate(zip(axes.flat, targets)):
    actual = y_test.iloc[:, i]
    pred   = best_pred[:, i]
    ax.scatter(actual, pred, alpha=0.4, s=15)
    mn, mx = actual.min(), actual.max()
    ax.plot([mn, mx], [mn, mx], 'r--')
    ax.set_title(t)

plt.tight_layout()
plt.savefig('predicted_vs_actual.png')

# ── plot 2 ─────────────────────────
names  = list(results.keys())
r2vals = [results[n]['R2'] for n in names]

plt.figure()
plt.bar(names, r2vals)
plt.title("Model Comparison")
plt.savefig('model_comparison.png')

# ── trend check ─────────────────────────
scaler2   = joblib.load('scaler.pkl')
rr_range  = np.linspace(1.5, 5.0, 60)
base      = [350, 1.5, 0.5, 15, 7, 0, 0.5]

test_rows = []
for rr in rr_range:
    row = base.copy()
    row[5] = rr
    test_rows.append(row)

test_scaled = scaler2.transform(test_rows)
trend_pred  = best_model.predict(test_scaled)

plt.figure()
plt.plot(rr_range, trend_pred[:, 0])
plt.xlabel('Reflux Ratio')
plt.ylabel('xD')
plt.savefig('trend_reflux_xD.png')

print("\nALL DONE ")
