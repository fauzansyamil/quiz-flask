import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from utils.weather_api import get_3day_forecast
import random

app = Flask(__name__)
# Ambil dari environment; fallback acak agar tidak ada secret yang di-commit
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(24).hex())

DATABASE = 'quiz_app.db'

# ==================== DATABASE INITIALIZATION ====================

def get_db_connection():
    """Membuat koneksi ke database SQLite"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inisialisasi database dan tabel jika belum ada"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabel users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            nickname TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            score INTEGER DEFAULT 0
        )
    ''')
    
    # Tabel questions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            choice1 TEXT NOT NULL,
            choice2 TEXT NOT NULL,
            choice3 TEXT NOT NULL,
            choice4 TEXT NOT NULL,
            correct_choice INTEGER NOT NULL
        )
    ''')
    
    # Cek apakah sudah ada pertanyaan, jika belum tambahkan data awal
    cursor.execute('SELECT COUNT(*) FROM questions')
    if cursor.fetchone()[0] == 0:
        questions_data = [
            ("Library Python yang paling populer untuk machine learning adalah?", 
             "scikit-learn", "NumPy", "Flask", "Matplotlib", 1),
            
            ("Apa fungsi utama dari TensorFlow?",
             "Training model machine learning", "Membuat website", "Mengirim email", "Mengedit gambar", 1),
            
            ("Apa yang dimaksud dengan supervised learning?",
             "Pembelajaran dengan data berlabel", "Pembelajaran tanpa data", "Pembelajaran mandiri", "Pembelajaran acak", 1),
            
            ("Library Python untuk deep learning yang dikembangkan oleh Facebook adalah?",
             "Keras", "PyTorch", "Pandas", "Matplotlib", 2),
            
            ("Algoritma mana yang digunakan untuk klasifikasi gambar?",
             "Linear Regression", "K-Means", "Convolutional Neural Network (CNN)", "Decision Tree", 3),
            
            ("Apa kepanjangan dari NLP dalam konteks AI?",
             "Natural Language Processing", "Neural Learning Process", "Network Layer Protocol", "Numeric Linear Programming", 1),
            
            ("Library Python untuk manipulasi dan analisis data adalah?",
             "Flask", "Django", "Pandas", "OpenCV", 3),
            
            ("Apa itu overfitting dalam machine learning?",
             "Model terlalu baik pada data training tapi buruk pada data baru", 
             "Model terlalu sederhana", 
             "Model tidak bisa dilatih", 
             "Model terlalu cepat", 1),
            
            ("Framework mana yang paling cocok untuk membuat chatbot AI?",
             "Bootstrap", "React", "Rasa / Transformers", "jQuery", 3),
            
            ("Apa fungsi dari activation function ReLU?",
             "Menghapus data", 
             "Mengubah nilai negatif menjadi 0 dan membiarkan nilai positif", 
             "Menambah layer", 
             "Menyimpan model", 2)
        ]
        
        cursor.executemany('''
            INSERT INTO questions (question, choice1, choice2, choice3, choice4, correct_choice)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', questions_data)
    
    conn.commit()
    conn.close()

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Halaman beranda dengan widget cuaca"""
    return render_template('index.html')

@app.route('/weather', methods=['POST'])
def weather():
    """Endpoint untuk menampilkan ramalan cuaca 3 hari"""
    city = request.form.get('city', '').strip()
    api_key = os.environ.get('OWM_API_KEY', '')
    
    if not api_key:
        flash('API Key OpenWeatherMap belum diatur! Silakan set environment variable OWM_API_KEY.', 'danger')
        return redirect(url_for('index'))
    
    if not city:
        flash('Nama kota tidak boleh kosong!', 'warning')
        return redirect(url_for('index'))
    
    try:
        forecast_data = get_3day_forecast(city, api_key)
        return render_template('index.html', forecast=forecast_data, city=city)
    except Exception as e:
        flash(f'Error mengambil data cuaca: {str(e)}', 'danger')
        return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Halaman dan proses registrasi user baru"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        nickname = request.form.get('nickname', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validasi input
        if not username or not nickname or not password:
            flash('Semua field harus diisi!', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Password dan konfirmasi password tidak cocok!', 'danger')
            return redirect(url_for('register'))
        
        # Cek username dan nickname sudah ada atau belum
        conn = get_db_connection()
        existing_user = conn.execute('SELECT * FROM users WHERE username = ? OR nickname = ?', 
                                     (username, nickname)).fetchone()
        
        if existing_user:
            conn.close()
            flash('Username atau Nickname sudah digunakan!', 'danger')
            return redirect(url_for('register'))
        
        # Hash password dan simpan ke database
        password_hash = generate_password_hash(password)
        conn.execute('INSERT INTO users (username, nickname, password_hash, score) VALUES (?, ?, ?, 0)',
                    (username, nickname, password_hash))
        conn.commit()
        conn.close()
        
        flash('Registrasi berhasil! Silakan login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Halaman dan proses login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username dan password harus diisi!', 'danger')
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            # Set session
            session['user_id'] = user['id']
            session['nickname'] = user['nickname']
            flash(f'Selamat datang, {user["nickname"]}!', 'success')
            return redirect(url_for('quiz'))
        else:
            flash('Username atau password salah!', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user dan hapus session"""
    session.clear()
    flash('Anda telah logout.', 'info')
    return redirect(url_for('index'))

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    """Halaman kuis - menampilkan pertanyaan acak dan memproses jawaban"""
    if 'user_id' not in session:
        flash('Anda harus login terlebih dahulu!', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Ambil skor user saat ini
    user = conn.execute('SELECT score FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    current_score = user['score'] if user else 0
    
    if request.method == 'POST':
        # Proses jawaban
        question_id = request.form.get('question_id')
        user_answer = request.form.get('answer')
        
        if question_id and user_answer:
            question = conn.execute('SELECT correct_choice FROM questions WHERE id = ?', 
                                   (question_id,)).fetchone()
            
            if question and int(user_answer) == question['correct_choice']:
                # Jawaban benar - tambah skor
                new_score = current_score + 10
                conn.execute('UPDATE users SET score = ? WHERE id = ?', 
                           (new_score, session['user_id']))
                conn.commit()
                flash('Jawaban benar! +10 poin', 'success')
                current_score = new_score
            else:
                flash('Jawaban salah! Coba lagi.', 'danger')
    
    # Ambil pertanyaan acak
    all_questions = conn.execute('SELECT * FROM questions').fetchall()
    conn.close()
    
    if not all_questions:
        flash('Belum ada pertanyaan dalam database!', 'warning')
        return redirect(url_for('index'))
    
    random_question = random.choice(all_questions)
    
    return render_template('quiz.html', 
                         question=random_question, 
                         current_score=current_score)

@app.route('/leaderboard')
def leaderboard():
    """Halaman papan peringkat"""
    conn = get_db_connection()
    users = conn.execute('SELECT nickname, score FROM users ORDER BY score DESC').fetchall()
    conn.close()
    
    return render_template('leaderboard.html', users=users)

# ==================== MAIN ====================

if __name__ == '__main__':
    # Inisialisasi database saat pertama kali dijalankan
    init_db()
    app.run(debug=True)