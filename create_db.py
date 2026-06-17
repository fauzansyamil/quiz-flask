import sqlite3

print("🔨 Membuat database quiz_app.db...")

conn = sqlite3.connect('quiz_app.db')
cursor = conn.cursor()

# Buat tabel users
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        nickname TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        score INTEGER DEFAULT 0
    )
''')
print("✅ Tabel users berhasil dibuat")

# Buat tabel questions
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
print("✅ Tabel questions berhasil dibuat")

# Insert 10 pertanyaan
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

print("✅ 10 pertanyaan berhasil ditambahkan")

conn.commit()
conn.close()

print("\n🎉 DATABASE BERHASIL DIBUAT!")
print("File: quiz_app.db")
print("Tabel: users, questions")
EOF