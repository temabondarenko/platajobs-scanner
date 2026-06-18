import os
import requests

# Читаем токены из секретов GitHub (настраиваются в Settings -> Secrets)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# Ключевые слова для поиска (поиск не зависит от регистра букв)
KEYWORDS = ["product", "продукт"]

# Публичный эндпоинт Greenhouse API для Plata Card
API_URL = "https://boards-api.greenhouse.io/v1/boards/platacard/jobs"
DB_FILE = "sent.txt"

def load_sent_ids():
    """Загружает ID уже отправленных вакансий из файла"""
    if not os.path.exists(DB_FILE):
        return set()
    with open(DB_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def save_sent_ids(sent_ids):
    """Сохраняет ID вакансий обратно в файл"""
    with open(DB_FILE, "w") as f:
        for vac_id in sorted(sent_ids):
            f.write(f"{vac_id}\n")

def check_vacancies():
    sent_ids = load_sent_ids()
    has_updates = False
    
    try:
        # Делаем запрос к API
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(API_URL, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f"Ошибка получения данных: Статус {response.status_code}")
            return
            
        data = response.json()
        vacancies = data.get("jobs", [])

        # Этот принт покажет в логах GitHub Actions, что сканирование прошло успешно
        print(f"Успешно сканировано! Всего найдено вакансий на сайте Plata: {len(vacancies)}")

        for vac in vacancies:
            # Принудительно делаем ID строкой для корректного сравнения с базой
            vac_id = str(vac.get("id"))
            title = vac.get("title", "")
            
            # Если вакансия уже обрабатывалась — пропускаем её
            if vac_id in sent_ids:
                continue
                
            # Проверяем, есть ли ключевые слова в названии
            if any(word in title.lower() for word in KEYWORDS):
                # Формируем прямую ссылку на красивую обертку сайта Plata
                link = f"https://careers.bancoplata.mx/vacancy/details?id={vac_id}"
                
                message = f"🔔 **Новая вакансия в Plata!**\n\n" \
                          f"Позиция: {title}\n" \
                          f"Ссылка: {link}"
                
                # Отправляем уведомление в Telegram
                tg_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
                payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
                
                tg_response = requests.post(tg_url, json=payload)
                if tg_response.status_code == 200:
                    print(f"Уведомление отправлено для вакансии ID {vac_id}: {title}")
                else:
                    print(f"Ошибка отправки в Telegram для ID {vac_id}: {tg_response.text}")
                
                sent_ids.add(vac_id)
                has_updates = True
                
        # Если появились новые вакансии — обновляем sent.txt на GitHub
        if has_updates:
            save_sent_ids(sent_ids)
            print("База данных sent.txt успешно обновлена.")
        else:
            print("Новых вакансий по заданным ключевым словам не найдено.")
            
    except Exception as e:
        print(f"Критическая ошибка во время выполнения скрипта: {e}")

if __name__ == "__main__":
    check_vacancies()
