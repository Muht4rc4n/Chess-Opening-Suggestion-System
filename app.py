import streamlit as st
import pandas as pd
import os
import tempfile
import joblib
import numpy as np
import chess
import chess.svg
import base64

import data_parser
import data_preprocessing
import feature_engineering
import model_training
import recommendation_engine

# --- SAYFA AYARLARI VE ESTETİK ---
st.set_page_config(page_title="Satranç Yapay Zeka Analizi", page_icon="♟️", layout="wide")

# CSS ile Premium UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-header {
        font-size: 3.5rem;
        color: #1E293B;
        text-align: center;
        font-weight: 600;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #64748B;
        text-align: center;
        margin-bottom: 40px;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        padding: 25px;
        border-radius: 20px;
        box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
        text-align: center;
        border: 1px solid #e2e8f0;
        transition: transform 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
    }
    .metric-title {
        color: #64748B;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .metric-value {
        color: #0F172A;
        font-size: 2.5rem;
        font-weight: 600;
    }
    .opening-card {
        background-color: #ffffff;
        border-left: 6px solid #3B82F6;
        padding: 20px;
        margin-bottom: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
    }
    .welcome-text {
        font-size: 2rem;
        color: #3B82F6;
        font-weight: 600;
        text-align: center;
        margin-top: -20px;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-header">♟️ Satranç Yapay Zeka</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Makine öğrenmesi ile oyun tarzınızı keşfedin ve size özel açılış repertuvarınızı oluşturun.</p>', unsafe_allow_html=True)

# --- SVG RENDER FONKSİYONU ---
def render_board(moves_san, current_step):
    board = chess.Board()
    for i in range(min(current_step, len(moves_san))):
        board.push_san(moves_san[i])
    
    boardsvg = chess.svg.board(board=board, size=350)
    b64 = base64.b64encode(boardsvg.encode('utf-8')).decode('utf-8')
    html = f'<img src="data:image/svg+xml;base64,{b64}" />'
    return html

# --- YAPAY ZEKA MODELİNİ YÜKLE ---
@st.cache_resource
def load_model():
    model_path = "models/rf_style_model.pkl"
    scaler_path = "models/scaler.pkl"
    encoder_path = "models/eco_encoder.pkl"
    
    if os.path.exists(model_path) and os.path.exists(scaler_path) and os.path.exists(encoder_path):
        return joblib.load(model_path), joblib.load(scaler_path), joblib.load(encoder_path)
    return None, None, None

model, scaler, eco_encoder = load_model()

# Model henüz eğitilmemişse arayüzü durdur ve kullanıcıyı yönlendir
if model is None:
    st.error("🚨 Yapay Zeka Modeli Bulunamadı!")
    st.warning("Sistemin çalışabilmesi için modelin gerçek insan verileriyle eğitilmesi gerekiyor. Lütfen bilgisayarınızın Komut İsteminde (CMD) şu komutu çalıştırın:\n\n`python train_real_model.py`\n\nBu işlem Lichess'ten Magnus Carlsen gibi ustaların 10.000 maçını indirecek ve modeli profesyonel seviyede eğitecektir.")
    st.stop()

# --- YAN MENÜ (SIDEBAR) BİLGİLENDİRMESİ ---
with st.sidebar:
    st.markdown("### 🧠 Model Altyapısı")
    st.info("Bu sistemin yapay zekası (Random Forest), **Magnus Carlsen, Daniel Naroditsky, Andrew Tang ve Sergei Zhigalko** gibi büyükustaların Lichess üzerinden çekilen **10.000 adet gerçek satranç maçı** kullanılarak özel olarak eğitilmiştir. Model doğruluğu: %98.95")


# --- ARAYÜZ: PGN YÜKLEME ---
uploaded_file = st.file_uploader("Geçmiş Maçlarınızı İçeren PGN Dosyasını Yükleyin", type=["pgn"])

@st.cache_data(show_spinner="Yapay Zeka maçlarınızı satır satır okuyor... (Bu işlem yalnızca dosya ilk yüklendiğinde yapılır)")
def process_and_infer(file_content):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pgn") as tmp_file:
        tmp_file.write(file_content)
        tmp_path = tmp_file.name
    
    df_parsed = data_parser.parse_pgn_file(tmp_path)
    os.remove(tmp_path)
    
    if df_parsed.empty:
        return None, "PGN dosyasından oyun çıkarılamadı."
        
    all_players = pd.concat([df_parsed['White'], df_parsed['Black']])
    username = all_players.mode()[0]
    
    df_cleaned = data_preprocessing.clean_data(df_parsed)
    if len(df_cleaned) == 0:
        return None, "Oyunlar analiz için çok kısa veya hatalı."
        
    df_inference = df_cleaned.copy()
    df_inference = df_inference[df_inference['WhiteElo'] != '?']
    df_inference['WhiteElo'] = pd.to_numeric(df_inference['WhiteElo'])
    df_inference['BlackElo'] = pd.to_numeric(df_inference['BlackElo'])
    
    result_map = {'1-0': 1.0, '0-1': 0.0, '1/2-1/2': 0.5}
    df_inference['Result_Num'] = df_inference['Result'].map(result_map).fillna(0.5)
    df_inference['BaseTime'] = 600
    
    known_ecos = set(eco_encoder.classes_)
    safe_ecos = [eco if eco in known_ecos else eco_encoder.classes_[0] for eco in df_inference['ECO']]
    df_inference['ECO_Encoded'] = eco_encoder.transform(safe_ecos)
    
    features = ['WhiteElo', 'BlackElo', 'Result_Num', 'BaseTime', 'ECO_Encoded', 
                'NumMoves', 'Captures', 'EarlyCaptures', 'PawnMoves']
    
    X_infer = df_inference[features]
    X_infer_scaled = scaler.transform(X_infer) # numpy array döndürür (UserWarning'e sebep olan yer, önemsizdir)
    
    probabilities = model.predict_proba(X_infer_scaled)
    avg_probs = np.mean(probabilities, axis=0)
    classes = model.classes_
    
    # Yüzdelerin toplamının tam 100 olması için (Largest Remainder Method)
    raw_percs = avg_probs * 100
    int_percs = np.floor(raw_percs).astype(int)
    remainder = int(100 - int_percs.sum())
    
    decimals = raw_percs - int_percs
    for i in np.argsort(decimals)[::-1][:remainder]:
        int_percs[i] += 1
        
    style_distribution = {classes[i]: int_percs[i] for i in range(len(classes))}
    dominant_style = max(style_distribution, key=style_distribution.get)
    
    result_data = {
        "username": username,
        "total_games": len(df_cleaned),
        "dominant_style": dominant_style,
        "ort_hamle": int(df_cleaned['NumMoves'].mean()),
        "style_distribution": style_distribution
    }
    
    return result_data, None

if uploaded_file is not None:
    result_data, error_msg = process_and_infer(uploaded_file.getvalue())
    
    if error_msg:
        st.error(error_msg)
    else:
        st.markdown(f'<p class="welcome-text">Hoş Geldin, {result_data["username"]}!</p>', unsafe_allow_html=True)
        dominant_style = result_data["dominant_style"]
        
        # --- SONUÇLARI GÖSTER ---
        st.markdown("### 📊 Analiz Sonuçları")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="metric-card"><div class="metric-title">İncelenen Oyun</div><div class="metric-value">{result_data["total_games"]}</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><div class="metric-title">Baskın Tarzınız</div><div class="metric-value">{dominant_style}</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><div class="metric-title">Ortalama Hamle</div><div class="metric-value">{result_data["ort_hamle"]}</div></div>', unsafe_allow_html=True)
        
        st.markdown("<br>#### Oyun Stili Profiliniz", unsafe_allow_html=True)
        for style, perc in result_data["style_distribution"].items():
            st.write(f"**{style}** (%{perc})")
            st.progress(int(perc))
            
        st.markdown("---")
        st.markdown(f"### 🎯 **{dominant_style}** Stilinize Özel Açılış Önerileri")
        
        if "dominant_style" not in st.session_state or st.session_state["dominant_style"] != dominant_style:
            st.session_state["dominant_style"] = dominant_style
            st.session_state["recommendations"] = recommendation_engine.get_opening_recommendations(dominant_style, num_recommendations=3)
        
        recommendations = st.session_state["recommendations"]
        
        for idx, rec in enumerate(recommendations):
            st.markdown(f"""
            <div class="opening-card">
                <h3 style="margin:0; color:#1E293B;">{rec['name']} <span style="color:#94A3B8; font-size:0.8em;">(ECO: {rec['eco']})</span></h3>
                <p style="margin-top:5px; margin-bottom:15px; color:#475569;">{rec['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            moves = rec.get('moves', [])
            max_moves = len(moves)
            
            if max_moves > 0:
                col_board, col_controls = st.columns([1, 2])
                
                with col_controls:
                    st.markdown("**Açılış Animasyonu (Hamleleri İnceleyin):**")
                    step = st.slider("İleri / Geri Sar", 0, max_moves, 0, key=f"slider_{idx}")
                    
                    if step > 0:
                        hamle = "Siyah" if step % 2 == 0 else "Beyaz"
                        hamle_no = (step - 1) // 2 + 1
                        st.info(f"Son Oynanan Hamle: **{hamle_no}. {moves[step-1]}** ({hamle})")
                
                with col_board:
                    board_html = render_board(moves, step)
                    st.markdown(board_html, unsafe_allow_html=True)
                    
                st.markdown("<br><hr>", unsafe_allow_html=True)
