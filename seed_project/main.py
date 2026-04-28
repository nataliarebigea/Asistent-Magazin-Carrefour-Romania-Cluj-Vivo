import os
import sqlite3
import json
from dotenv import load_dotenv
from google import genai

# 1. Configurare Mediu
load_dotenv()
GOOGLE_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_KEY:
    print(" EROARE: Pune cheia API în .env!")
    exit()

# Inițializăm clientul standard
client = genai.Client(api_key=GOOGLE_KEY)

# --- 2. BAZA DE DATE ---
def init_db():
    if not os.path.exists('data'): os.makedirs('data')
    conn = sqlite3.connect('data/inventory.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS inventory (id INTEGER PRIMARY KEY, item TEXT, stock INTEGER, price REAL)')
    cursor.execute("INSERT OR IGNORE INTO inventory VALUES (1, 'Paine Artizanala', 50, 4.50), (2, 'Lapte Napolact', 20, 7.20), (3, 'Mere de Voinesti', 100, 5.50)")
    conn.commit()
    conn.close()

# --- 3. ISTORIC ---
def load_history():
    try:
        if not os.path.exists('logs/chat_history.json'): return []
        with open('logs/chat_history.json', 'r') as f:
            data = json.load(f)
            return [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in data]
    except: return []

def save_history(local_history):
    if not os.path.exists('logs'): os.makedirs('logs')
    try:
        history_to_save = [{"role": msg["role"], "content": msg["parts"][0]["text"]} for msg in local_history]
        with open('logs/chat_history.json', 'w') as f:
            json.dump(history_to_save, f, indent=4)
    except: pass

# --- 4. LOGICA PRINCIPALĂ ---
def main_menu():
    init_db()
    local_history = load_history()
    
    # --- SCHIMBARE AICI: Folosim Gemini 3.0 ---
    MODEL_ID = "gemini-3-flash-preview" 
    
    try:
        print(f" Conectare la {MODEL_ID}...")
        chat = client.chats.create(model=MODEL_ID, history=local_history)
    except Exception as e:
        print(f" EROARE LA PORNIRE: {e}")
        return

    while True:
        print(f"\n---  Carrefour Assistant ({MODEL_ID}) ---")
        print("1. Inventar | 2. Chat AI | 3. Iesire")
        choice = input("Alege: ")

        if choice == "1":
            search = input("Caută produs: ")
            conn = sqlite3.connect('data/inventory.db')
            res = conn.execute("SELECT * FROM inventory WHERE item LIKE ?", (f'%{search}%',)).fetchall()
            if res:
                for r in res: print(f" {r[1]} - Stoc: {r[2]} - {r[3]} RON")
            else: print(" Produsul nu a fost găsit.")
            conn.close()
        
        elif choice == "2":
            user_in = input("\nTu: ")
            if user_in.lower() in ['exit', 'quit']: break
            if not user_in.strip(): continue
            
            prompt = user_in
            if not local_history:
                prompt = f"Sistem: Ești asistent Carrefour România. Răspunde scurt. Utilizator: {user_in}"

            try:
                response = chat.send_message(prompt)
                print(f"\n AI: {response.text}")
                
                local_history.append({"role": "user", "parts": [{"text": user_in}]})
                local_history.append({"role": "model", "parts": [{"text": response.text}]})
                save_history(local_history)
            except Exception as e:
                if "429" in str(e):
                    print("\n LIMITĂ ATINSĂ (429). Google cere o pauză.")
                    print(" Sfat: Șterge folderul 'logs' și așteaptă 1 minut.")
                else:
                    print(f"\n EROARE: {e}")

        elif choice == "3": break

if __name__ == "__main__":
    main_menu() 