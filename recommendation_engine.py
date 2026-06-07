import random

def get_opening_recommendations(predicted_style, num_recommendations=3):
    """
    Belirlenen oyun stiline (Agresif, Defansif, Dengeli) göre en uygun satranç açılışlarını önerir.
    Aşama 5 gereksinimlerini karşılar. (Hamle animasyonları için güncellendi)
    """
    
    # Oyun stillerine göre açılış veritabanı (Repertuvar)
    openings_db = {
        "Agresif": [
            {"name": "King's Gambit", "eco": "C30", "desc": "Merkezi erken parçalayıp hızlıca şaha saldırmayı hedefleyen keskin bir açılış.", "moves": ["e4", "e5", "f4", "exf4", "Nf3", "g5", "Bc4", "Bg7", "O-O", "d6"]},
            {"name": "Smith-Morra Gambit", "eco": "B21", "desc": "Sicilya Savunmasına karşı beyazlarla inisiyatif ve açık hatlar elde etmek için piyon feda edilir.", "moves": ["e4", "c5", "d4", "cxd4", "c3", "dxc3", "Nxc3", "Nc6", "Nf3", "d6"]},
            {"name": "Dragon Variation", "eco": "B70", "desc": "Siyahlarla çaprazı kontrol edip zıt kanatlara rok atarak inanılmaz karmaşık ataklar sunar.", "moves": ["e4", "c5", "Nf3", "d6", "d4", "cxd4", "Nxd4", "Nf6", "Nc3", "g6"]},
            {"name": "Evans Gambit", "eco": "C51", "desc": "İtalyan Açılışı'nda piyon feda ederek hızlı gelişim ve merkez kontrolü hedefler.", "moves": ["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5", "b4", "Bxb4", "c3", "Ba5"]},
            {"name": "Fried Liver Attack", "eco": "C57", "desc": "Siyahın zayıf f7 karesine doğrudan saldıran, taş fedası içeren agresif bir varyanttır.", "moves": ["e4", "e5", "Nf3", "Nc6", "Bc4", "Nf6", "Ng5", "d5", "exd5", "Nxd5", "Nxf7"]}
        ],
        "Defansif": [
            {"name": "Caro-Kann Defense", "eco": "B10", "desc": "Çok sağlam piyon yapısıyla siyahların şah güvenliğini garantiye aldığı konumsal bir savunmadır.", "moves": ["e4", "c6", "d4", "d5", "e5", "Bf5", "Nf3", "e6", "Be2", "Nd7"]},
            {"name": "French Defense", "eco": "C00", "desc": "Merkezi e6 ve d5 piyonlarıyla kapatarak oyunun hızını yavaşlatan ve stratejik manevralar gerektiren sağlam bir açılış.", "moves": ["e4", "e6", "d4", "d5", "e5", "c5", "c3", "Nc6", "Nf3", "Qb6"]},
            {"name": "Slav Defense", "eco": "D10", "desc": "Vezir Gambiti'ne karşı d5 piyonunu c6 ile destekleyerek güçlü bir merkez oluşturan sabırlı bir sistem.", "moves": ["d4", "d5", "c4", "c6", "Nf3", "Nf6", "Nc3", "dxc4", "a4", "Bf5"]},
            {"name": "London System", "eco": "D02", "desc": "Beyazlarla oynarken teoriden çok sağlam bir konumsal yapıya odaklanan, riskin minimum olduğu bir açılıştır.", "moves": ["d4", "d5", "Bf4", "Nf6", "e3", "c5", "c3", "Nc6", "Nd2", "e6"]},
            {"name": "Petrov's Defense", "eco": "C42", "desc": "Simetrik ve oldukça eşitlikçi yapısıyla beraberlik şansının da yüksek olduğu, taş değişimlerine yatkın savunma.", "moves": ["e4", "e5", "Nf3", "Nf6", "Nxe5", "d6", "Nf3", "Nxe4", "d4", "d5"]}
        ],
        "Dengeli": [
            {"name": "Ruy Lopez", "eco": "C60", "desc": "Hem konumsal hem de taktiksel zenginlik sunan, satrancın en temel ve dengeli açılışlarındandır.", "moves": ["e4", "e5", "Nf3", "Nc6", "Bb5", "a6", "Ba4", "Nf6", "O-O", "Be7"]},
            {"name": "Q.G. Declined", "eco": "D30", "desc": "Merkezde klasik bir mücadele sunan, ne aşırı keskin ne de çok pasif olan köklü bir sistem.", "moves": ["d4", "d5", "c4", "e6", "Nc3", "Nf6", "Bg5", "Be7", "e3", "O-O"]},
            {"name": "Italian Game", "eco": "C50", "desc": "Merkeze baskı kuran, gelişimin ve güvenliğin aynı anda sağlandığı çok yönlü bir açılış.", "moves": ["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5", "c3", "Nf6", "d3", "d6"]},
            {"name": "English Opening", "eco": "A10", "desc": "Doğrudan merkeze piyon sürmek yerine c4 piyonu ile kanattan merkeze baskı kuran esnek bir sistem.", "moves": ["c4", "e5", "Nc3", "Nf6", "Nf3", "Nc6", "g3", "d5", "cxd5", "Nxd5"]},
            {"name": "Reti Opening", "eco": "A04", "desc": "Hipermodern bir yaklaşım. Rakibin merkezi almasına izin verip sonradan yıkmayı hedefler, esnek ve dengelidir.", "moves": ["Nf3", "d5", "c4", "c6", "g3", "Nf6", "Bg2", "Bf5", "O-O", "e6"]}
        ]
    }
    
    style_key = predicted_style if predicted_style in openings_db else "Dengeli"
    available_openings = openings_db[style_key]
    
    recommended_list = random.sample(available_openings, min(num_recommendations, len(available_openings)))
    
    return recommended_list

if __name__ == "__main__":
    # Test amaçlı
    styles = ["Agresif", "Defansif", "Dengeli"]
    for s in styles:
        print(f"\n[{s}] Stili İçin Öneriler:")
        recs = get_opening_recommendations(s)
        for i, rec in enumerate(recs, 1):
            print(f"{i}. {rec['name']} (ECO: {rec['eco']}) - {rec['desc']}")
