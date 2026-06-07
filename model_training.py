import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import joblib
import os

def train_and_evaluate_models(X, y):
    """
    Modelleri eğitir ve performanslarını karşılaştırarak ekrana yazdırır.
    Aşama 4 gereksinimlerini karşılar.
    """
    # 1. Veri setini %80 Eğitim (Train) ve %20 Test olarak ayırma
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print(f"Eğitim Verisi Boyutu: {len(X_train)}")
    print(f"Test Verisi Boyutu: {len(X_test)}\n")
    
    # 2. Modellerin Tanımlanması
    models = {
        "Random Forest (Ana Model)": RandomForestClassifier(n_estimators=100, random_state=42),
        "Support Vector Machines (SVM)": SVC(kernel='rbf', probability=True, random_state=42),
        "K-Nearest Neighbors (KNN)": KNeighborsClassifier(n_neighbors=5)
    }
    
    trained_models = {}
    
    # 3. Model Eğitimi ve Değerlendirme
    print("-" * 50)
    print("MODEL DEĞERLENDİRME SONUÇLARI")
    print("-" * 50)
    
    for name, model in models.items():
        # Eğit
        model.fit(X_train, y_train)
        trained_models[name] = model
        
        # Test verisi üzerinden tahmin yap
        y_pred = model.predict(X_test)
        
        # Sınıflandırma problemi çok sınıflı (Agresif, Defansif, Dengeli) olduğu için average='weighted' kullanıyoruz
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        cm = confusion_matrix(y_test, y_pred)
        
        print(f"Model: {name}")
        print(f"Accuracy (Doğruluk)  : {acc:.4f}")
        print(f"Precision (Kesinlik) : {prec:.4f}")
        print(f"Recall (Duyarlılık)  : {rec:.4f}")
        print(f"F1-Score             : {f1:.4f}")
        print("Confusion Matrix (Karmaşıklık Matrisi):")
        print(cm)
        print("-" * 50)
        
    return trained_models["Random Forest (Ana Model)"]

def save_model(model, scaler, le_eco, model_path="models"):
    """
    Eğitilmiş Ana Modeli ve Dönüştürücüleri ileriki aşamalar (UI/Öneri) için kaydeder.
    """
    if not os.path.exists(model_path):
        os.makedirs(model_path)
        
    joblib.dump(model, os.path.join(model_path, "rf_style_model.pkl"))
    joblib.dump(scaler, os.path.join(model_path, "scaler.pkl"))
    joblib.dump(le_eco, os.path.join(model_path, "eco_encoder.pkl"))
    
    print(f"Model ve dönüştürücüler '{model_path}' klasörüne başarıyla kaydedildi.")

if __name__ == "__main__":
    # Test amaçlı
    # main.py dosyasından bu modüle X ve y aktarılacak
    pass
