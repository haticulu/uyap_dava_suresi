import pandas as pd
import numpy as np
import json
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, AdaBoostRegressor, ExtraTreesRegressor
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib


df = pd.read_excel('yargitay_ceza_verisi.xlsx')


suc_turu_zorluk = {
    'Hakaret': 1, 'Tehdit': 2, 'Dilekçe Hakkının Kullanılmasının Engellenmesi': 3,
    'Eğitim ve Öğretimin Engellenmesi': 4, 'Taksirle Yaralama': 5, 'Taksirle Öldürme': 6,
    'Kasten Yaralama': 7, 'Bilişim Sistemine Girme': 8, 'Kamu Görevinin Terki ve Yapılmaması': 9,
    'Rüşvet': 10, 'İhaleye Fesat Karıştırma': 10, 'Kasten Öldürme': 10, 'Silahlı Örgüt': 10,
    'Suçu ve Suçluyu Övme': 8
}

ONCELIK_MAP = {
    'Yok': 0,
    'Var': 1
}

DURUSMA_MAP = {
    'Yok': 0,
    'Var': 1
}

YARGITAY_BOLUM_MAP = {
    '1. Ceza Dairesi': 0,
    '2. Ceza Dairesi': 1,
    '3. Ceza Dairesi': 2,
    '4. Ceza Dairesi': 3,
    '5. Ceza Dairesi': 4,
    '6. Ceza Dairesi': 5,
    '7. Ceza Dairesi': 6,
    '8. Ceza Dairesi': 7,
    '9. Ceza Dairesi': 8,
    '10. Ceza Dairesi': 9,
    '11. Ceza Dairesi': 10,
    '12. Ceza Dairesi': 11,
    'Ceza Genel Kurulu': 12
}

df['suc_turu_kod'] = df['suc_turu'].map(suc_turu_zorluk)
df['yargitay_bolumu_kod'] = df['yargitay_bolumu'].map(YARGITAY_BOLUM_MAP)
df['oncelik_kod'] = df['oncelik'].map(ONCELIK_MAP)
df['durusma_durumu_kod'] = df['durusma_durumu'].map(DURUSMA_MAP)

X = df[[
    'tutuklu_sayisi', 'sanik_sayisi', 'dosya_koli', 'dosya_cuval',
    'suc_turu_kod', 'yargitay_bolumu_kod',
    'oncelik_kod', 'durusma_durumu_kod'
]].values

y = df['dava_suresi_gun'].values


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model tanımlamaları - Pipeline içinde normalizasyon yapılacak
models = {
    'Linear Regression': LinearRegression(),
    'Ridge Regression': Ridge(alpha=1.0),
    'Lasso Regression': Lasso(alpha=1.0),
    'Elastic Net': ElasticNet(alpha=1.0, l1_ratio=0.5),
    'Decision Tree': DecisionTreeRegressor(random_state=42),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'Extra Trees': ExtraTreesRegressor(n_estimators=100, random_state=42),
    'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
    'AdaBoost': AdaBoostRegressor(n_estimators=100, random_state=42),
    'SVR (RBF)': SVR(kernel='rbf', C=1.0, gamma='scale'),
    'SVR (Linear)': SVR(kernel='linear', C=1.0),
    'SVR (Poly)': SVR(kernel='poly', C=1.0, degree=3),
    'K-Nearest Neighbors': KNeighborsRegressor(n_neighbors=5),
    'Neural Network': MLPRegressor(hidden_layer_sizes=(100, 50), max_iter=500, random_state=42)
}


results = {}

for name, model in models.items():
    # Pipeline oluştur: önce normalizasyon, sonra model
    # Pipeline içinde StandardScaler ve model birlikte çalışır
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('model', model)
    ])
    
    try:
        # Pipeline ile eğitim ve tahmin - normalizasyon otomatik yapılır
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            'pipeline': pipeline,
            'mae': mae,
            'mse': mse,
            'r2': r2,
            'predictions': y_pred,
            'status': 'ok'
        }
        
        
        
    except Exception as e:
        results[name] = {
            'pipeline': None,
            'mae': float('inf'),
            'mse': float('inf'),
            'r2': -float('inf'),
            'predictions': None,
            'status': f'Hata: {str(e)[:50]}'
        }
        print(f"Hata: {str(e)[:50]}")



# En iyi modeli MAE'ye göre seçiyoruz (düşük MAE = daha iyi)
best_mae = float('inf')
best_model_name = ""
best_pipeline = None
best_r2 = 0

for name, result in results.items():
    if result['status'] == 'ok':
        if result['mae'] < best_mae:
            best_mae = result['mae']
            best_r2 = result['r2']
            best_model_name = name
            best_pipeline = result['pipeline']
    
# Tüm modellerin sonuçlarını göster
print("\n" + "="*70)
print("TÜM MODELLERİN PERFORMANS SONUÇLARI")
print("="*70)
print(f"{'Model':<30} {'R²':<10} {'MAE':<12} {'MSE':<12} {'Durum':<10}")
print("-"*70)

for name, result in results.items():
    if result['status'] == 'ok':
        print(f"{name:<30} {result['r2']:<10.3f} {result['mae']:<12.2f} {result['mse']:<12.2f} {'✓':<10}")
    else:
        print(f"{name:<30} {'-':<10} {'-':<12} {'-':<12} {'✗':<10}")

print("="*70)
print(f"\n En iyi model (MAE'ye göre): {best_model_name}")
print(f"MAE: {results[best_model_name]['mae']:.2f} gun")
print(f"R²: {results[best_model_name]['r2']:.3f}")
print(f"MSE: {results[best_model_name]['mse']:.2f}")

if best_pipeline is not None:
    # Pipeline'ı kaydediyoruz - içinde hem scaler hem de model var
    # Tahmin yaparken pipeline'ı yükleyip direkt kullanabilirsiniz
    joblib.dump(best_pipeline, 'dava_suresi_modeli.pkl')
    
    model_metrics = {
        'model_name': best_model_name,
        'mae': round(results[best_model_name]['mae'], 2),
        'mse': round(results[best_model_name]['mse'], 2),
        'r2': round(results[best_model_name]['r2'], 3)
    }
    
    with open('model_metrics.json', 'w', encoding='utf-8') as f:
        json.dump(model_metrics, f, ensure_ascii=False, indent=2)
