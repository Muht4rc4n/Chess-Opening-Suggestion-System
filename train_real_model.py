import urllib.request
import time
import os

import data_parser
import data_preprocessing
import feature_engineering
import model_training

def download_lichess_games(player, max_games, filepath):
    """Lichess API üzerinden kullanıcının son maçlarını indirir ve dosyaya ekler."""
    url = f"https://lichess.org/api/games/user/{player}?max={max_games}"
    print(f"-> {player} adlı ustanın {max_games} maçı Lichess üzerinden indiriliyor...")
    
    req = urllib.request.Request(url, headers={'User-Agent': 'ChessAI-Project'})
    try:
        with urllib.request.urlopen(req) as response, open(filepath, 'ab') as out_file:
            # Gelen veriyi chunk'lar halinde yazıyoruz ki RAM şişmesin
            while True:
                chunk = response.read(8192)
                if not chunk:
                    break
                out_file.write(chunk)
        print(f"   [OK] {player} maçları başarıyla indirildi.")
    except Exception as e:
        print(f"   [HATA] İndirme başarısız: {e}")

def main():
    if not os.path.exists("data"):
        os.makedirs("data")
        
    filepath = "data/real_training.pgn"
    
    # Eski dosyayı temizle (üzerine yazmaması için)
    if os.path.exists(filepath):
        os.remove(filepath)
        
    # Dünyaca ünlü oyuncular ve aktif Lichess hesapları (Toplam 10.000 maç)
    players = {
        "DrNykterstein": 2500,   # Magnus Carlsen
        "RebeccaHarris": 2500,   # Daniel Naroditsky
        "penguingim1": 2500,     # Andrew Tang
        "Zhigalko_Sergei": 2500  # Sergei Zhigalko
    } 
    
    print("=" * 60)
    print(" GERÇEK İNSAN VERİSİ İLE MODEL EĞİTİMİ (10.000 MAÇ)")
    print("=" * 60)
    
    for p, count in players.items():
        download_lichess_games(p, count, filepath)
        # Lichess API kısıtlamalarına takılmamak için 2 saniye bekle
        time.sleep(2) 
        
    print("\nAdım 1: PGN Verileri Ayrıştırılıyor...")
    print("Lütfen bekleyin, 10.000 maçın tek tek hamleleri simüle ediliyor (Bu işlem bilgisayarınıza göre 2-4 dakika sürebilir).")
    df_parsed = data_parser.parse_pgn_file(filepath)
    
    print("\nAdım 2: Veri Ön İşleme ve Etiketleme yapılıyor...")
    df_cleaned = data_preprocessing.clean_data(df_parsed)
    df_labeled = data_preprocessing.preprocess_and_label(df_cleaned)
    
    print("\nAdım 3: Özellik Çıkarımı (Feature Engineering)...")
    X_scaled, y, le_eco, scaler = feature_engineering.engineer_features(df_labeled)
    
    print("\nAdım 4: Model Eğitiliyor...")
    model = model_training.train_and_evaluate_models(X_scaled, y)
    
    print("\nAdım 5: Model Kaydediliyor...")
    model_training.save_model(model, scaler, le_eco)
    
    print("\n" + "=" * 60)
    print(" [BAŞARILI] YZ Modeli 10.000 gerçek büyükusta maçıyla kalıcı olarak eğitildi!")
    print(" Artık 'streamlit run app.py' komutuyla projeyi kusursuz kullanabilirsiniz.")
    print("=" * 60)

if __name__ == "__main__":
    main()
