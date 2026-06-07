import chess.pgn
import pandas as pd
import os
import chess

def parse_pgn_file(file_path):
    """
    Belirtilen PGN dosyasını okur ve oyun verilerini bir Pandas DataFrame'ine dönüştürür.
    Ayrıca Aşama 2 ve 3 için gerekli oyun içi istatistikleri (taş değişimleri, piyon hamleleri vb.) çıkarır.
    """
    data = []
    
    if not os.path.exists(file_path):
        print(f"Hata: Dosya bulunamadı - {file_path}")
        return pd.DataFrame()

    print(f"'{file_path}' dosyası okunuyor ve hamleler analiz ediliyor. Lütfen bekleyin...")
    
    with open(file_path, "r", encoding="utf-8") as pgn_file:
        while True:
            game = chess.pgn.read_game(pgn_file)
            if game is None:
                break
                
            headers = game.headers
            
            white_player = headers.get("White", "Unknown")
            black_player = headers.get("Black", "Unknown")
            white_elo = headers.get("WhiteElo", "?")
            black_elo = headers.get("BlackElo", "?")
            result = headers.get("Result", "*")
            opening = headers.get("Opening", "Unknown")
            eco = headers.get("ECO", "Unknown")
            time_control = headers.get("TimeControl", "Unknown")
            
            board = game.board()
            moves = []
            captures = 0
            early_captures = 0
            pawn_moves = 0
            
            for i, move in enumerate(game.mainline_moves()):
                moves.append(move.uci())
                
                # Taş değişimi (capture) kontrolü
                if board.is_capture(move):
                    captures += 1
                    if i < 20: # İlk 20 yarım hamle (10 tam hamle) içi erken taş değişimi
                        early_captures += 1
                
                # Piyon hamlesi kontrolü
                piece = board.piece_at(move.from_square)
                if piece and piece.piece_type == chess.PAWN:
                    pawn_moves += 1
                    
                board.push(move)
            
            num_moves = len(moves)
            move_sequence = " ".join(moves)
            
            game_data = {
                "White": white_player,
                "Black": black_player,
                "WhiteElo": white_elo,
                "BlackElo": black_elo,
                "Result": result,
                "Opening": opening,
                "ECO": eco,
                "TimeControl": time_control,
                "NumMoves": num_moves,
                "Captures": captures,
                "EarlyCaptures": early_captures,
                "PawnMoves": pawn_moves,
                "MoveSequence": move_sequence
            }
            
            data.append(game_data)
            
    df = pd.DataFrame(data)
    print(f"Okuma işlemi tamamlandı. Toplam {len(df)} oyun bulundu.")
    return df

if __name__ == "__main__":
    sample_file = "data/sample.pgn"
    df = parse_pgn_file(sample_file)
    if not df.empty:
        print("\nVeri Setinin İlk 5 Satırı:")
        print(df.head())
