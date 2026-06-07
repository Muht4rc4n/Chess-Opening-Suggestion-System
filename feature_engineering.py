import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder

def engineer_features(df):
    """
    Kategorik verileri sayısallaştırır ve sayısal verileri normalize eder.
    Aşama 3 hedeflerini gerçekleştirir.
    """
    if df.empty:
        return df, None, None
        
    df_engineered = df.copy()
    
    # 1. Elo Değerlerini Sayısallaştırma (Eksik veya '?' olanları temizle/doldur)
    df_engineered = df_engineered[df_engineered['WhiteElo'] != '?']
    df_engineered = df_engineered[df_engineered['BlackElo'] != '?']
    df_engineered['WhiteElo'] = pd.to_numeric(df_engineered['WhiteElo'])
    df_engineered['BlackElo'] = pd.to_numeric(df_engineered['BlackElo'])
    
    # 2. Oyun Sonucunu Sayısallaştırma (Beyazın perspektifinden)
    # '1-0': 1 (Beyaz kazandı), '0-1': 0 (Siyah kazandı), '1/2-1/2': 0.5 (Berabere)
    result_map = {'1-0': 1.0, '0-1': 0.0, '1/2-1/2': 0.5}
    df_engineered['Result_Num'] = df_engineered['Result'].map(result_map)
    df_engineered = df_engineered.dropna(subset=['Result_Num']) # Geçersiz sonuçları at
    
    # 3. Süre Kontrolünü (TimeControl) Sayısallaştırma (Saniye cinsinden taban süre)
    # Örn: '300+0' veya '600+5' -> Sadece taban süreyi (300, 600) al
    def extract_base_time(tc):
        if tc == '-' or tc == 'Unknown':
            return np.nan
        try:
            return int(tc.split('+')[0])
        except:
            return np.nan
            
    df_engineered['BaseTime'] = df_engineered['TimeControl'].apply(extract_base_time)
    # Eksik TimeControl verilerini medyan ile dolduruyoruz
    median_time = df_engineered['BaseTime'].median()
    df_engineered['BaseTime'] = df_engineered['BaseTime'].fillna(median_time)
    
    # 4. Açılış (ECO Kodları) Kategorik Verisini Sayısallaştırma (Label Encoding)
    # ECO kodları A00-E99 arasındadır. LabelEncoder ile 0-500 arası sayılara dönüştürülür.
    le_eco = LabelEncoder()
    df_engineered['ECO_Encoded'] = le_eco.fit_transform(df_engineered['ECO'])
    
    # 5. Özellik (X) ve Hedef (y) Değişkenlerin Ayrılması
    # Modelin öğrenmesi için sadece sayısal ve anlamlı özellikleri (feature) seçiyoruz
    features = [
        'WhiteElo', 'BlackElo', 'Result_Num', 'BaseTime', 'ECO_Encoded', 
        'NumMoves', 'Captures', 'EarlyCaptures', 'PawnMoves'
    ]
    
    X = df_engineered[features]
    y = df_engineered['oyuncu_stili']
    
    # 6. Sayısal Verilerin Ölçeklendirilmesi (StandardScaler)
    # Tüm özelliklerin aynı ölçekte olması algoritmaların (özellikle SVM, KNN) performansını artırır.
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Pandas DataFrame olarak geri döndür (sütun isimleri kaybolmasın)
    X_scaled_df = pd.DataFrame(X_scaled, columns=features)
    
    print(f"Özellik çıkarımı tamamlandı. Kullanılan özellikler: {features}")
    print(f"Toplam Veri Sayısı: {len(X_scaled_df)}")
    
    return X_scaled_df, y, le_eco, scaler

if __name__ == "__main__":
    # Test amaçlı
    # df = pd.read_csv("data/labeled_games.csv")
    # X, y, le, scaler = engineer_features(df)
    pass
