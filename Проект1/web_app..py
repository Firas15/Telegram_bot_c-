from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
DB_NAME = 'quiz_results.db'
CLEAR_PASSWORD = "12345"  # Замените на свой пароль


def format_db_date(date_str):
    """Форматирует дату из базы данных в читаемый вид"""
    try:
        # Пробуем разные форматы даты
        for fmt in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S'):
            try:
                return datetime.strptime(date_str, fmt).strftime('%d.%m.%Y %H:%M')
            except ValueError:
                continue
        return date_str  # Если не удалось распарсить, возвращаем как есть
    except (TypeError, AttributeError):
        return "Неизвестная дата"


@app.route('/')
def show_results():
    """Отображает все результаты тестирования"""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Проверяем существование таблицы
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='results'")
        if not cursor.fetchone():
            return render_template('results.html', results=[], total=0)

        # Получаем все результаты
        cursor.execute('''
            SELECT full_name, group_name, score, total_questions, test_date 
            FROM results 
            ORDER BY test_date DESC
        ''')
        results = []
        for row in cursor.fetchall():
            full_name, group, score, total, date = row
            results.append({
                'full_name': full_name,
                'group': group,
                'score': score,
                'total': total,
                'date': format_db_date(date),
                'percent': round((score / total) * 100, 1) if total > 0 else 0
            })

        conn.close()
        return render_template('results.html', results=results, total=len(results))

    except Exception as e:
        return f"Ошибка базы данных: {str(e)}", 500


@app.route('/clear', methods=['GET', 'POST'])
def clear_results():
    """Очищает все результаты"""
    if request.method == 'POST':
        if request.form.get('password') != CLEAR_PASSWORD:
            return "Неверный пароль", 403

        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM results")
            conn.commit()
            conn.close()
            return redirect('/?cleared=1')
        except Exception as e:
            return f"Ошибка при очистке: {str(e)}", 500

    return '''
        <div style="max-width: 500px; margin: 50px auto; padding: 20px; border: 1px solid #ddd; text-align: center;">
            <h2>Очистка результатов</h2>
            <form method="post">
                <input type="password" name="password" placeholder="Введите пароль" required
                       style="width: 100%; padding: 10px; margin: 10px 0; box-sizing: border-box;">
                <button type="submit" style="background: red; color: white; border: none; padding: 10px 20px;">
                    Очистить все результаты
                </button>
            </form>
            <p><a href="/" style="color: #333;">← Назад к результатам</a></p>
        </div>
    '''


if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        print(f"Файл базы данных '{DB_NAME}' будет создан автоматически")

    app.run(host='0.0.0.0', port=5000, debug=True)