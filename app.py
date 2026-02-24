import os
import json
import hmac
import hashlib
import urllib.parse
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "habitmaster-secret-key-2026"

# Токен твоего бота
BOT_TOKEN = "8534219584:AAHW2T8MTmoR3dJN_bQDtru49lUSx401QqA"

def check_telegram_authorization(init_data: str) -> bool:
    """Проверяет подпись данных от Telegram"""
    try:
        parsed_data = urllib.parse.parse_qs(init_data)
        hash_value = parsed_data.get('hash', [''])[0]
        
        data_check_list = []
        for key in sorted(parsed_data.keys()):
            if key != 'hash':
                data_check_list.append(f"{key}={parsed_data[key][0]}")
        data_check_string = '\n'.join(data_check_list)
        
        secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
        
        hmac_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac_hash == hash_value
    except Exception as e:
        print(f"Auth error: {e}")
        return False

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def utility_processor():
    def format_date(date_str):
        if not date_str:
            return ''
        try:
            dt = datetime.fromisoformat(date_str)
            return dt.strftime('%d.%m.%Y')
        except:
            return date_str
    
    def format_number(num):
        if num >= 1000000:
            return f"{num/1000000:.1f}M"
        elif num >= 1000:
            return f"{num/1000:.1f}K"
        return str(num)
    
    return dict(format_date=format_date, format_number=format_number)

# ВРЕМЕННЫЕ ДАННЫЕ (пока нет базы данных)
def get_user_stats(user_id):
    return {
        'user': {
            'first_name': 'Тестовый',
            'level': 5,
            'xp': 450,
            'coins': 1200,
            'current_streak': 7,
            'longest_streak': 14,
            'joined_date': '2026-01-01',
            'referral_code': 'TEST123'
        },
        'stats': {
            'total_habits': 8,
            'total_completed': 156,
            'active_goals': 3,
            'completed_goals': 2,
            'achievements': 5,
            'referrals': 2,
            'daily_stats': [
                {'date': '2026-02-18', 'habits_completed': 3},
                {'date': '2026-02-19', 'habits_completed': 5},
                {'date': '2026-02-20', 'habits_completed': 4},
                {'date': '2026-02-21', 'habits_completed': 6},
                {'date': '2026-02-22', 'habits_completed': 7},
                {'date': '2026-02-23', 'habits_completed': 5},
                {'date': '2026-02-24', 'habits_completed': 8},
            ],
            'category_stats': [
                {'category': 'Чтение', 'count': 45},
                {'category': 'Спорт', 'count': 38},
                {'category': 'Вода', 'count': 42},
                {'category': 'Медитация', 'count': 31},
            ]
        }
    }

def get_achievements(user_id):
    achievements = [
        {"id": 1, "name": " Новичок", "desc": "Создай первую привычку", "icon": "", "earned": True},
        {"id": 2, "name": " Стабильный", "desc": "7 дней подряд", "icon": "", "earned": True},
        {"id": 3, "name": " Марафонец", "desc": "30 дней подряд", "icon": "", "earned": False},
        {"id": 4, "name": " Целеустремленный", "desc": "100 выполнений", "icon": "", "earned": True},
        {"id": 5, "name": " Бегун", "desc": "Пробежать 100 км", "icon": "", "earned": False},
        {"id": 6, "name": " Качок", "desc": "100 тренировок", "icon": "", "earned": False},
        {"id": 7, "name": " Аквамарин", "desc": "500 стаканов воды", "icon": "", "earned": True},
        {"id": 8, "name": " Йог", "desc": "50 медитаций", "icon": "", "earned": False},
        {"id": 9, "name": " Соня", "desc": "100 дней здорового сна", "icon": "", "earned": False},
        {"id": 10, "name": " Книголюб", "desc": "Прочитать 10 книг", "icon": "", "earned": True},
    ]
    return achievements

def get_library_articles(user_id):
    categories = [
        {
            "name": " Фундамент",
            "icon": "",
            "articles": [
                {"title": "Сон  точка возврата", "content": "Сон важнее всего. Недосып снижает IQ на 10-15 пунктов. Норма сна: 7-9 часов.", "read_time": "5 мин", "read": False, "favorite": False},
                {"title": "Еда как топливо", "content": "Избегай сахарных качелей. Ешь белок, клетчатку, полезные жиры. Пей 1.5-2л воды.", "read_time": "4 мин", "read": True, "favorite": False},
                {"title": "Вода и гидратация", "content": "Вода необходима для всех процессов в организме. Пей равномерно в течение дня.", "read_time": "3 мин", "read": False, "favorite": False},
            ]
        },
        {
            "name": " Привычки",
            "icon": "",
            "articles": [
                {"title": "Петля привычки", "content": "Триггер  Действие  Награда. Меняй действие, оставляя триггер и награду.", "read_time": "6 мин", "read": True, "favorite": True},
                {"title": "Система минимума", "content": "Делай маленькие действия: 1 страница, 1 отжимание, 3 вдоха. Главное - начать.", "read_time": "4 мин", "read": False, "favorite": False},
            ]
        },
        {
            "name": " Продуктивность",
            "icon": "",
            "articles": [
                {"title": "Метод Помодоро", "content": "25 минут работы, 5 минут отдыха. После 4 циклов - большой перерыв 15-30 мин.", "read_time": "4 мин", "read": False, "favorite": False},
                {"title": "Матрица Эйзенхауэра", "content": "Важно/срочно  делай сразу. Важно/не срочно  планируй.", "read_time": "5 мин", "read": True, "favorite": False},
            ]
        },
        {
            "name": " Мотивация",
            "icon": "",
            "articles": [
                {"title": "Как не бросать", "content": "Фокусируйся на системе, а не на цели. Наслаждайся процессом.", "read_time": "5 мин", "read": False, "favorite": False},
                {"title": "Сила привычек", "content": "Твоя жизнь - это сумма твоих привычек. Меняй привычки - меняй жизнь.", "read_time": "6 мин", "read": True, "favorite": True},
            ]
        },
    ]
    return {
        'categories': categories,
        'total_articles': 9,
        'read_count': 3,
        'progress': 33
    }

def get_shop_items(user_id):
    items = [
        {"id": 1, "name": " Темная тема", "price": 500, "icon": "", "desc": "Эксклюзивная темная тема для профиля", "type": "cosmetic", "can_afford": True, "purchased": False},
        {"id": 2, "name": " Детальная статистика", "price": 300, "icon": "", "desc": "Расширенные графики и аналитика", "type": "feature", "can_afford": True, "purchased": False},
        {"id": 3, "name": " Умножитель опыта x2", "price": 800, "icon": "", "desc": "24 часа двойного опыта", "type": "booster", "duration": "24ч", "can_afford": True, "purchased": False},
        {"id": 4, "name": " Защита серии", "price": 400, "icon": "", "desc": "Защити свою серию от сброса (3 шт)", "type": "booster", "uses": 3, "can_afford": True, "purchased": True},
        {"id": 5, "name": " Премиум рамка", "price": 600, "icon": "", "desc": "Золотая рамка для профиля", "type": "cosmetic", "can_afford": False, "purchased": False},
        {"id": 6, "name": " Кристалл удачи", "price": 200, "icon": "", "desc": "Случайный приз от 50 до 500 монет", "type": "lootbox", "can_afford": True, "purchased": False},
    ]
    return {
        'items': items,
        'user_coins': 1200,
        'recommended': [item for item in items if not item['purchased'] and item['can_afford']][:3]
    }

@app.route('/')
def index():
    init_data = request.args.get('tgWebAppData', '')
    
    if init_data and check_telegram_authorization(init_data):
        try:
            parsed = urllib.parse.parse_qs(init_data)
            user_data = json.loads(parsed.get('user', ['{}'])[0])
            session['user_id'] = user_data.get('id', 123456)
            session['user_name'] = user_data.get('first_name', 'Пользователь')
            session['username'] = user_data.get('username', '')
            session['photo_url'] = user_data.get('photo_url', '')
            return redirect(url_for('home'))
        except Exception as e:
            print(f"Error parsing user data: {e}")
    
    # Для теста без Telegram
    session['user_id'] = 123456
    session['user_name'] = 'Тестовый'
    return redirect(url_for('home'))

@app.route('/home')
@login_required
def home():
    user_id = session.get('user_id', 123456)
    data = get_user_stats(user_id)
    return render_template('home.html', **data)

@app.route('/library')
@login_required
def library():
    user_id = session.get('user_id', 123456)
    library_data = get_library_articles(user_id)
    return render_template('library.html', **library_data)

@app.route('/shop')
@login_required
def shop():
    user_id = session.get('user_id', 123456)
    shop_data = get_shop_items(user_id)
    return render_template('shop.html', **shop_data)

@app.route('/stats')
@login_required
def stats():
    user_id = session.get('user_id', 123456)
    data = get_user_stats(user_id)
    return render_template('stats.html', **data)

@app.route('/achievements')
@login_required
def achievements():
    user_id = session.get('user_id', 123456)
    achievements_list = get_achievements(user_id)
    return render_template('achievements.html', achievements=achievements_list)

@app.route('/profile')
@login_required
def profile():
    user_id = session.get('user_id', 123456)
    data = get_user_stats(user_id)
    data['username'] = session.get('username', '')
    data['photo_url'] = session.get('photo_url', '')
    return render_template('profile.html', **data)

@app.route('/share')
@login_required
def share():
    user_id = session.get('user_id', 123456)
    data = get_user_stats(user_id)
    text = f" Мой прогресс в HabitMaster Pro!\n\n"
    text += f" Уровень: {data['user']['level']}\n"
    text += f" XP: {data['user']['xp']}\n"
    text += f" Серия: {data['user']['current_streak']} дней\n"
    text += f" Выполнено: {data['stats']['total_completed']}\n"
    text += f" Достижений: {data['stats']['achievements']}"
    
    return jsonify({'text': text})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
