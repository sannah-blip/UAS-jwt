# JWT Catatan Keuangan — FastAPI + MariaDB & Frontend

Final Project UAS — Integrasi Sistem (Backend FastAPI + JWT Authentication + MariaDB via Laragon + Frontend Dashboard).

---

## 🛠️ Tech Stack

- **Backend**: FastAPI, Uvicorn, python-jose (JWT HS256), passlib (bcrypt), PyMySQL.
- **Database**: MariaDB / MySQL (via Laragon / phpMyAdmin).
- **Frontend**: Single-page dashboard HTML + CSS + Vanilla JS (disajikan langsung oleh FastAPI).

---

## 🚀 Panduan Instalasi & Menjalankan (Full Tutorial)

### 1. Prasyarat
Pastikan komputer kamu sudah terinstall:
- **Python** (versi 3.9+)
- **Laragon** (untuk menjalankan Apache & MariaDB / phpMyAdmin)

### 2. Clone Repository
```bash
git clone https://github.com/sannah-blip/UAS-jwt.git
cd UAS-jwt
```

### 3. Install Dependencies Python
Buka terminal dan install library yang dibutuhkan:
```bash
pip install fastapi uvicorn "python-jose[cryptography]" "passlib[bcrypt]" pymysql bcrypt
```

### 4. Setup Database (MariaDB via Laragon)
1. Buka aplikasi **Laragon**, lalu klik **Start All** (pastikan MariaDB menyala).
2. Buka browser dan akses **[http://localhost/phpmyadmin](http://localhost/phpmyadmin)**.
3. Buat database baru dengan nama **`kulyeah_db`** (atau sesuai dengan konfigurasi `DB_NAME` di `API - FAST-API/main.py`).

### 5. Konfigurasi Database di Backend
Pastikan konfigurasi database di file `API - FAST-API/main.py` sudah sesuai dengan Laragon kamu:
```python
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "kulyeah_db"
```

### 6. Jalankan Server FastAPI
Masuk ke folder API lalu jalankan Uvicorn:
```bash
cd "API - FAST-API"
python -m uvicorn main:app --reload --port 8010
```

### 7. Akses Aplikasi di Browser
- **Frontend Dashboard**: [http://127.0.0.1:8010/frontend](http://127.0.0.1:8010/frontend)
- **Interactive API Docs (Swagger UI)**: [http://127.0.0.1:8010/docs](http://127.0.0.1:8010/docs)

---

## 👤 Akun Default & Registrasi

Saat pertama kali server dijalankan, sistem otomatis membuat akun admin default:
- **Username**: `admin`
- **Password**: `agung123`

Kamu juga bisa mendaftarkan user baru melalui endpoint **`POST /register`** (via Swagger UI atau Postman) dengan body JSON:
```json
{
  "username": "namabaru",
  "password": "passwordkamu",
  "role": "user"
}
```

---

## 📡 Daftar Endpoint API

| Method | Endpoint | Keterangan | Auth Required |
|---|---|---|---|
| POST | `/login` | Login user, mengembalikan token JWT | ❌ |
| POST | `/register` | Mendaftarkan user baru | ❌ |
| GET | `/me` | Cek info user yang sedang login | ✅ (Bearer Token) |
| GET | `/transactions` | Mendapatkan daftar transaksi (bisa filter `?month=YYYY-MM`) | ✅ (Bearer Token) |
| POST | `/transactions` | Menambah transaksi baru (income / expense) | ✅ (Bearer Token) |
| PUT | `/transactions/{id}` | Mengupdate data transaksi | ✅ (Bearer Token) |
| DELETE | `/transactions/{id}` | Menghapus transaksi | ✅ (Bearer Token) |
| GET | `/transactions/summary` | Ringkasan bulanan (Total Income, Expense, Net & Grafik Kategori) | ✅ (Bearer Token) |

---

## 💡 Fitur Frontend Dashboard
- **Login / Logout**: Masuk dengan akun kamu atau logout untuk berganti akun.
- **Ringkasan Bulanan**: Kartu informasi Total Pemasukan, Pengeluaran, dan Sisa Saldo (Net).
- **Grafik Kategori**: Visualisasi batang pengeluaran per kategori.
- **Form CRUD Transaksi**: Form untuk menambah, mengedit, dan menghapus transaksi dengan cepat.
