import pandas as pd
import numpy as np

def clean_data(df):
    """
    1. Eksik bilgi içeren, çok kısa süren veya hatalı PGN kayıtlarını temizler.
    """
    print(f"Temizleme öncesi veri sayısı: {len(df)}")
    
    # Eksik verileri çıkar
    df = df.dropna()
    
    # Çok kısa süren oyunları çıkar (örneğin 10 tam hamleden az süren oyunlar)
    # Satrançta hızlı pes etmeler vb. analiz için yetersiz veri sunar.
    df = df[df['NumMoves'] >= 10]
    
    # Sonucu belirsiz olan oyunları çıkar
    df = df[df['Result'] != '*']
    
    print(f"Temizleme sonrası veri sayısı: {len(df)}")
    return df

def heuristic_style_labeler(row, avg_moves):
    """
    Veriye `oyuncu_stili` adında yeni bir hedef (target) değişken sütunu ekler.
    Kural Tabanlı Etiketleme:
    - Agresif: Taş değişim sıklığı erken ve yüksekse, oyunlar ortalama hamle sayısından kısa sürüyorsa.
    - Defansif: Piyon hamleleri yoğunluktaysa, taş değişimleri geç oluyorsa, oyun süresi ve hamle sayısı uzunsa.
    - Dengeli: Diğer durumlarda.
    """
    moves = row['NumMoves']
    captures = row['Captures']
    early_captures = row['EarlyCaptures']
    pawn_moves = row['PawnMoves']
    
    # Hamlelere göre oranlar
    capture_rate = captures / moves if moves > 0 else 0
    pawn_move_rate = pawn_moves / moves if moves > 0 else 0
    
    # Agresif Kuralı
    # İlk 10 hamlede en az 3 taş değişimi, yüksek değişim oranı ve ortalamadan daha kısa süren oyun
    if early_captures >= 3 and capture_rate > 0.15 and moves < avg_moves * 0.9:
        return 'Agresif'
        
    # Defansif Kuralı
    # Piyon hamlelerinin oranı yüksek, erken taş değişimi az ve oyun ortalamadan uzun sürmüşse
    if pawn_move_rate > 0.25 and early_captures <= 1 and moves > avg_moves * 1.1:
        return 'Defansif'
        
    # Diğer Durumlar
    return 'Dengeli'

def preprocess_and_label(df):
    """
    Tüm Aşama 2 sürecini (Veri Temizleme ve Etiketleme) çalıştırır.
    """
    if df.empty:
        print("Hata: Girdi DataFrame'i boş!")
        return df

    # 1. Adım: Veri Temizleme
    df = clean_data(df)
    
    if df.empty:
        print("Uyarı: Temizleme sonrası veri kalmadı!")
        return df
        
    # 2. Adım: Ortalama hamle sayısını hesapla (etiketleme mantığı referansı için)
    avg_moves = df['NumMoves'].mean()
    print(f"Veri setindeki ortalama hamle sayısı: {avg_moves:.2f}")
    
    # 3. Adım: Etiketleme (oyuncu_stili)
    df['oyuncu_stili'] = df.apply(lambda row: heuristic_style_labeler(row, avg_moves), axis=1)
    
    print("\nStil Dağılımı:")
    print(df['oyuncu_stili'].value_counts())
    
    return df

if __name__ == "__main__":
    # Test amaçlı
    # Önce parser ile PGN okunur, sonra bu DataFrame bu fonksiyona verilir.
    pass
