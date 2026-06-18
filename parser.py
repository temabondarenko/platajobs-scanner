import os
import requests

# Читаем токены из секретов GitHub
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
KEYWORDS = ["product", "продукт"]

# НОВЫЙ АДРЕС API (Greenhouse)
API_URL = "https://boards-api.greenhouse.io/v1/boards/platacard/jobs"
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
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(API_URL, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f"Ошибка получения данных: Статус {response.status_code}")
            return
            
        data = response.json()
        # В Greenhouse список вакансий всегда лежит в ключе 'jobs'
        vacancies = data.get("jobs", [])

        for vac in vacancies:
            # В Greenhouse ID приходит как число (int), принудительно делаем строкой
            vac_id = str(vac.get("id"))
            title = vac.get("title", "")
            
            if vac_id in sent_ids:
                continue
                
            # Проверяем ключевые слова в названии вакансии
            if any(word in title.lower() for word in KEYWORDS):
                # Формируем красивую прямую ссылку на мексиканский сайт Plata
                link = f"https://careers.bancoplata.mx/vacancy/details?id={vac_id}"
                
                message = f"🔔 **Новая вакансия в Plata!**\n\n" \
                          f"Позиция: {title}\n" \
                          f"Ссылка: {link}"
                
                # Отправка в Telegram
                tg_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
                requests.post(tg_url, json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"})
                
                sent_ids.add(vac_id)
                has_updates = True
                
        if has_updates:
            save_sent_ids(sent_ids)
            print("База данных sent.txt успешно обновлена.")
        else:
            print("Новых вакансий по заданным ключевым словам не найдено.")
            
    except Exception as e:
        print(f"Ошибка во время выполнения скрипта: {e}")

if __name__ == "__main__":
    check_vacancies()
