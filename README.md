# JWT Catatan Keuangan — FastAPI + Frontend

Final Project UAS — Integrasi Sistem (Backend FastAPI + JWT & Frontend).

## Fitur

- Login username & password → JWT access token (Bearer).
- CRUD transaksi keuangan: income / expense, kategori, bulan (`YYYY-MM`), deskripsi.
- Ringkasan bulan: total income, total expense, net, dan pengeluaran per kategori (untuk grafik).

## Tech Stack

- Backend: FastAPI, Uvicorn, python-jose (JWT HS256), passlib[bcrypt], Pydantic.
- Frontend: HTML + CSS + vanilla JS (dipegang oleh FastAPI dari `API - FAST-API/static/index.html`).
- Database: in-memory (Python dict), reset saat server restart.

## Cara Menjalankan

1. Install dependencies:

```bash
pip install fastapi uvicorn "python-jose[cryptography]" "passlib[bcrypt]"
```

2. Jalankan backend:

```bash
cd "API - FAST-API"
python -m uvicorn main:app --reload --port 8010
```

3. Buka browser:

```
http://127.0.0.1:8010/frontend
```

## Login

- Username: `admin`
- Password: `agung123`

## Endpoint API

| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/login` | Login, dapat token JWT |
| GET | `/transactions?month=YYYY-MM` | List transaksi (auth) |
| POST | `/transactions` | Buat transaksi (auth) |
| PUT | `/transactions/{id}` | Update transaksi (auth) |
| DELETE | `/transactions/{id}` | Hapus transaksi (auth) |
| GET | `/transactions/summary?month=YYYY-MM` | Ringkasan income/expense + per kategori (auth) |

Semua endpoint transaksi wajib Bearer token dari `/login`.

## Catatan

- Secret key JWT masih hardcoded (wajib ganti untuk produksi).
- Database masih in-memory, jadi data tidak persist setelah server restart.
- `requirements.txt` belum mencakup semua dependency yang dipakai (fastapi, jose, passlib, dll).
