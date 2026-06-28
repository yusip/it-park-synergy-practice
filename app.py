from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Инициализация базы данных SQLite для заметок и логов экспертной системы
def init_db():
    conn = sqlite3.connect("it_park.db")
    cursor = conn.cursor()
    # Таблица для заметок (Кейс 4)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    # Таблица для результатов скоринга (Кейс 3)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            startup_name TEXT NOT NULL,
            status TEXT NOT NULL,
            recommendation TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# HTML-шаблон (всё в одном файле для простоты)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Панель управления IT-Парка (Султанов Ю.У.)</title>
    <style>
        body { font-family: Arial, sans-serif; background-color: #f4f6f9; margin: 0; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h1, h2 { color: #333; border-bottom: 2px solid #0056b3; padding-bottom: 5px; }
        .section { margin-bottom: 40px; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fafafa; }
        label { font-weight: bold; display: block; margin-top: 10px; }
        input[type="text"], textarea, select { width: 100%; padding: 8px; margin-top: 5px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 4px; }
        button { background-color: #0056b3; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; margin-top: 12px; }
        button:hover { background-color: #004085; }
        .note-card, .log-card { background: white; padding: 10px; margin-top: 10px; border-left: 5px solid #0056b3; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
        .status-ОДОБРЕНО { color: green; font-weight: bold; }
        .status-ОТКЛОНЕНО { color: red; font-weight: bold; }
        .status-НА_ДОРАБОТКУ { color: orange; font-weight: bold; }
    </style>
</head>
<body>
<div class="container">
    <h1>Цифровая платформа филиала IT Park в Каракалпакстане</h1>
    <p>Работу выполнил студент группы ОБИ-12209МОвр: <strong>Султанов Ю.У.</strong></p>

    <!-- КЕЙС №3: Экспертная система скоринга стартапов -->
    <div class="section">
        <h2>Кейс №3: Экспертная система скоринга стартапов</h2>
        <form action="/run-scoring" method="POST">
            <label>Название стартап-проекта:</label>
            <input type="text" name="startup_name" required placeholder="Например: AI-Karakalpakstan">
            
            <label>Есть ли у проекта рабочий MVP (прототип)?</label>
            <select name="has_mvp">
                <option value="1">Да</option>
                <option value="0">Нет</option>
            </select>

            <label>Соответствует ли код ОКЭД ИТ-деятельности?</label>
            <select name="correct_oked">
                <option value="1">Да</option>
                <option value="0">Нет</option>
            </select>

            <label>Готов ли бизнес-план и финансовая модель?</label>
            <select name="has_bp">
                <option value="1">Да</option>
                <option value="0">Нет</option>
            </select>

            <label>Зарегистрирована ли компания в Республике Каракалпакстан?</label>
            <select name="region_match">
                <option value="1">Да</option>
                <option value="0">Нет</option>
            </select>

            <button type="submit">Запустить логический вывод (Скоринг)</button>
        </form>

        <h3>Логи последних проверок экспертной системы:</h3>
        {% for log in logs %}
            <div class="log-card">
                <strong>Проект:</strong> {{ log['startup_name'] }} | 
                <strong>Вердикт:</strong> <span class="status-{{ log['status'] }}">{{ log['status'] }}</span><br>
                <strong>Рекомендация:</strong> {{ log['recommendation'] }}
            </div>
        {% endfor %}
    </div>

    <!-- КЕЙС №4: Мобильное/Веб-приложение для заметок совещаний -->
    <div class="section">
        <h2>Кейс №4: Модуль заметок и протоколов совещаний</h2>
        <form action="/add-note" method="POST">
            <label>Тема совещания / ИТ-проект:</label>
            <input type="text" name="title" required placeholder="Например: Обсуждение акселерации стартапов">
            
            <label>Текст протокола (заметки):</label>
            <textarea name="content" rows="4" required placeholder="Введите ключевые итоги встречи..."></textarea>
            
            <button type="submit">Сохранить заметку в SQLite</button>
        </form>

        <h3>Сохраненные заметки:</h3>
        {% for note in notes %}
            <div class="note-card">
                <h4>{{ note['title'] }}</h4>
                <p>{{ note['content'] }}</p>
            </div>
        {% endfor %}
    </div>
</div>
</body>
</html>
"""

@app.route('/')
def index():
    conn = sqlite3.connect("it_park.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    notes = cursor.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    logs = cursor.execute("SELECT * FROM scoring_logs ORDER BY id DESC").fetchall()
    conn.close()
    
    return render_template_string(HTML_TEMPLATE, notes=notes, logs=logs)

@app.route('/add-note', method=['POST'])
def add_note():
    title = request.form['title']
    content = request.form['content']
    
    conn = sqlite3.connect("it_park.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/run-scoring', method=['POST'])
def run_scoring():
    name = request.form['startup_name']
    mvp = int(request.form['has_mvp'])
    oked = int(request.form['correct_oked'])
    bp = int(request.form['has_bp'])
    region = int(request.form['region_match'])
    
    # Механизм вывода на основе продукционной матрицы (Кейс 3)
    r1_passed = (mvp == 1 and oked == 1)
    
    if r1_passed and bp == 1 and region == 1:
        status = "ОДОБРЕНО"
        rec = "Компания соответствует критериям резидента ИТ-Парка. Выдать налоговые преференции."
    elif not r1_passed:
        status = "ОТКЛОНЕНО"
        rec = "Отказ по техническим правилам R1/R4. Отсутствует MVP или ИТ-код деятельности."
    else:
        status = "НА_ДОРАБОТКУ"
        rec = "Направить стартап на доработку бизнес-плана в инкубатор филиала."

    conn = sqlite3.connect("it_park.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO scoring_logs (startup_name, status, recommendation) VALUES (?, ?, ?)", (name, status, rec))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
