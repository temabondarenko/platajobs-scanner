import os
import json
import requests

# Читаем токены из секретов GitHub
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
KEYWORDS = ["product", "продукт"]
API_URL = "https://careers.bancoplata.mx/api/v1/vacancies"
DB_FILE = "sent.txt"

def load_sent_ids():
    if not os.path.exists(DB_FILE):
        return set()
    with open(DB_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def save_sent_ids(sent_ids):
    with open(DB_FILE, "w") as f:
        for vac_id in sorted(sent_ids):
            f.write(f"{vac_id}\n")

def check_vacancies():
    sent_ids = load_sent_ids()
    has_updates = False
    
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get(API_URL, headers=headers, timeout=15)
        if response.status_code != 200:
            return
            
        data = response.json()
        vacancies = data.get("items", data) if isinstance(data, dict) else data

        for vac in vacancies:
            vac_id = str(vac.get("id"))
            title = vac.get("title", "")
            
            if vac_id in sent_ids:
                continue
                
            if any(word in title.lower() for word in KEYWORDS):
                link = f"https://careers.bancoplata.mx/vacancy/details?id={vac_id}"
                message = f"🔔 **Новая вакансия!**\n\nПозиция: {title}\nСсылка: {link}"
                
                tg_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
                requests.post(tg_url, json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"})
                
                sent_ids.add(vac_id)
                has_updates = True
                
        if has_updates:
            save_sent_ids(sent_ids)
            
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    check_vacancies()