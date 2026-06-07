import urllib.request
import json
import sys
import os

def download_all_chesscom_games(username):
    print(f"Satranç.com (Chess.com) sunucularına bağlanılıyor: {username} ...")
    
    # 1. Kullanıcının oyun arşivlerinin (ay ay ayrılmış) listesini al
    archives_url = f"https://api.chess.com/pub/player/{username}/games/archives"
    req = urllib.request.Request(archives_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            archives = data.get("archives", [])
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"HATA: '{username}' adında bir kullanıcı bulunamadı. Lütfen adınızı doğru yazdığınızdan emin olun.")
        else:
            print(f"Bağlantı hatası: {e}")
        return
    except Exception as e:
        print(f"Beklenmeyen bir hata oluştu: {e}")
        return

    if not archives:
        print("Bu kullanıcıya ait herhangi bir maç geçmişi bulunamadı.")
        return

    print(f"Toplam {len(archives)} aylık maç geçmişi bulundu. Dosyalar birleştirilip tek bir PGN yapılıyor...")
    
    filename = f"{username}_tum_oyunlar.pgn"
    
    # Eskisi varsa sil
    if os.path.exists(filename):
        os.remove(filename)

    # 2. Her bir ayın verisini indirip tek PGN dosyasına yaz
    with open(filename, "wb") as out_file:
        for index, month_url in enumerate(archives, 1):
            pgn_url = month_url + "/pgn"
            print(f"[{index}/{len(archives)}] İndiriliyor: {month_url.split('/')[-2]}-{month_url.split('/')[-1]} ...")
            
            try:
                pgn_req = urllib.request.Request(pgn_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                with urllib.request.urlopen(pgn_req) as pgn_resp:
                    out_file.write(pgn_resp.read())
                    out_file.write(b"\n\n") # Maçlar arasına boşluk bırak
            except Exception as e:
                print(f"Bu ayki oyunlar indirilirken hata oluştu: {e}")
                
    print("\n" + "="*50)
    print(f"MUHTEŞEM! Tüm zamanlara ait bütün maçlarınız başarıyla indirildi.")
    print(f"Dosya Adı: {filename}")
    print("Artık bu dosyayı direkt olarak Streamlit arayüzümüze sürükleyip bırakabilirsiniz!")
    print("="*50)

if __name__ == "__main__":
    print("--- Chess.com Toplu Maç İndirici ---")
    kullanici_adi = input("Lütfen Chess.com Kullanıcı Adınızı Yazın: ").strip()
    if kullanici_adi:
        download_all_chesscom_games(kullanici_adi)
    else:
        print("Kullanıcı adı boş bırakılamaz.")
