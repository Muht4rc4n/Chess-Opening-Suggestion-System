# SatrancYZ (Chess AI Analyzer & Recommender)

SatrancYZ, Lichess platformu üzerinden çekilmiş büyükusta maçlarını (Magnus Carlsen, vb.) analiz ederek, oyuncuların tarzını belirleyen ve onlara özel açılış tavsiyelerinde bulunan bir makine öğrenmesi projesidir.

## Özellikler
- **Kişiselleştirilmiş Oyun Tarzı Tespiti:** Kendi `.pgn` dosyalarınızı yükleyerek oyun tarzınızı (Agresif, Taktiksel, Pozisyonel vb.) Random Forest modeliyle keşfedin.
- **Açılış Önerileri:** Tespit edilen oyun tarzınıza en uygun satranç açılış repertuvarları.
- **Görsel Animasyon:** Streamlit ve `chess.svg` kullanılarak açılış hamlelerinin interaktif görselleştirilmesi.
- **Büyük Veri İşleme:** Binlerce satranç maçının özellik mühendisliği (Feature Engineering) ile analiz edilmesi.

## Teknolojiler
- Python
- Streamlit (Web Arayüzü)
- Scikit-learn (Random Forest Classification)
- Python-Chess (Tahta ve hamle simülasyonu)
- Pandas & Numpy

## Kurulum ve Kullanım
1. Projeyi klonlayın.
2. Gerekli kütüphaneleri yükleyin: `pip install -r requirements.txt`
3. (İsteğe Bağlı) Modeli kendi verilerinizle eğitmek için: `python train_real_model.py`
4. Uygulamayı başlatın: `streamlit run app.py`
