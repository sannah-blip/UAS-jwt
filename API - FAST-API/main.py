
import pymysql
import pymysql.cursors
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.responses import FileResponse



# SILAHKAN DI CLONE DAN DI RUN UNTUK MENCOBA API INI. JANGAN LUPA UNTUK MENGGANTI SECRET_KEY DENGAN KEY YANG LEBIH AMAN.
#SAYA AKAN CEK DIPERTEMUAN SELANJUTNYA DAN SAYA BERHARAP SEMUA SUDAH BISA MENGGUNAKAN FASTAPI DAN JWT UNTUK AUTENTIKASI DAN CRUD.
# FASTAPI
app = FastAPI(
    title="FastAPI CRUD + JWT",
    version="1.0.0"
)
# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# JWT CONFIGURATION
SECRET_KEY = "rahasia_super_aman_ganti_dengan_key_acak"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# PASSWORD HASH
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)
# HTTP BEARER
security = HTTPBearer()
# MODEL DATA
class Item(BaseModel):
    name: Optional[str] = None
    Umur: Optional[int] = None
    description: Optional[str] = None
    price: Optional[float] = None

# MODEL TRANSACTION
class Transaction(BaseModel):
    amount: float
    type: str  # "income" atau "expense"
    category: str
    month: str  # format "YYYY-MM"
    description: Optional[str] = None
# MODEL LOGIN
class LoginRequest(BaseModel):
    username: str
    password: str
#Jika ingin mendapatkan hashed password bcrypt dari password seperti agung123, Anda bisa menggunakan Python dengan library bcrypt.
#pip install bcrypt
ppwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

password = "agung123"

hashed = pwd_context.hash(password)

print("Password :", password)
print("Hash     :", hashed)

print(
    "Verifikasi :",
    pwd_context.verify(password, hashed)
)
# DATABASE
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "kulyeah_db"

class DBConn:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, params=None):
        cur = self.conn.cursor(pymysql.cursors.DictCursor)
        cur.execute(sql, params or ())
        return cur

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

def get_db():
    return DBConn(
        pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
        )
    )

def init_db():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "username VARCHAR(50) PRIMARY KEY, "
        "hashed_password VARCHAR(255) NOT NULL, "
        "role VARCHAR(20) NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS items ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "username VARCHAR(50) NOT NULL, "
        "name VARCHAR(255), "
        "umur INT, "
        "description TEXT, "
        "price FLOAT)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS transactions ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "username VARCHAR(50) NOT NULL, "
        "amount FLOAT NOT NULL, "
        "type VARCHAR(20) NOT NULL, "
        "category VARCHAR(50) NOT NULL, "
        "month VARCHAR(7) NOT NULL, "
        "description TEXT)"
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (username, hashed_password, role) VALUES (%s, %s, %s)",
        ("admin", hashed, "admin"),
    )
    conn.commit()
    conn.close()

init_db()

def get_user(username: str):
    conn = get_db()
    user = conn.execute(
        "SELECT username, hashed_password, role FROM users WHERE username = %s",
        (username,),
    ).fetchone()
    conn.close()
    if user is None:
        return None
    return {
        "username": user["username"],
        "hashed_password": user["hashed_password"],
        "role": user["role"],
    }
# VERIFY PASSWORD
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    try:
        return pwd_context.verify(
            plain_password,
            hashed_password
        )
    except Exception:
        return False
    
# CREATE JWT TOKEN
def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
):
    to_encode = data.copy()
    expire = (
        datetime.now(timezone.utc)
        +
        (
            expires_delta
            or timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        )
    )
    to_encode.update({
        "exp": expire
    })
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    return encoded_jwt
# GET CURRENT USER

# GET CURRENT USER
def get_current_user(
    credentials: HTTPAuthorizationCredentials =
        Depends(security)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token tidak valid atau telah kedaluwarsa.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")
        role = payload.get("role")

        if not username or not role:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = get_user(username)

    if user is None:
        raise credentials_exception

    return user
# ROOT
@app.get("/")
async def root():
    return {
        "message": "FastAPI CRUD API is running",
        "authentication": "JWT",
    }
# LOGIN
@app.post("/login")
async def login(
    request: LoginRequest
):
    user = get_user(
        request.username
    )
    # Username tidak ditemukan
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah",
        )
    # Cek password
    password_valid = verify_password(
        request.password,
        user["hashed_password"]
    )
    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah",
        )
    # Generate JWT
    access_token = create_access_token({
        "sub":
            user["username"],
        "role":
            user["role"],
    })
    return {
        "access_token":
            access_token,
        "token_type":
            "bearer",
    }
# CEK USER LOGIN
@app.get("/me")
async def get_me(
    current_user: dict =
        Depends(get_current_user)

):
    return {
        "username":
            current_user["username"],
        "role":
            current_user["role"],
    }
# CREATE - POST
# WAJIB JWT SUDAH LOGIN
@app.post("/items/{item_id}")
async def create_item(
    item_id: int,
    item: Item,
    current_user: dict =
        Depends(get_current_user)
):
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Item already exists"
        )
    conn = get_db()
    conn.execute(
        "INSERT INTO items (id, username, name, umur, description, price) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (item_id, current_user["username"], item.name, item.Umur, item.description, item.price),
    )
    conn.commit()
    conn.close()
    conn = get_db()
    created = conn.execute(
        "SELECT * FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    return {
        "message":
            f"Item created successfully by "
            f"{current_user['username']}",

        "item":
            {
                "id": created["id"],
                "username": created["username"],
                "name": created["name"],
                "Umur": created["umur"],
                "description": created["description"],
                "price": created["price"],
            },
    }
# READ - GET
# TIDAK WAJIB JWT
@app.get("/items/{item_id}")
async def read_item(
    item_id: int
):
    conn = get_db()
    item = conn.execute(
        "SELECT * FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item nggak Ada"
        )
    return {
        "item_id":
            item_id,
        "item":
            {
                "id": item["id"],
                "username": item["username"],
                "name": item["name"],
                "Umur": item["umur"],
                "description": item["description"],
                "price": item["price"],
            },
    }
# UPDATE - PUT
# WAJIB JWT
@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Item,
    current_user: dict =
        Depends(get_current_user)
):
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    conn = get_db()
    conn.execute(
        "UPDATE items SET name = %s, umur = %s, description = %s, price = %s WHERE id = %s",
        (item.name, item.Umur, item.description, item.price, item_id),
    )
    conn.commit()
    conn.close()
    conn = get_db()
    updated = conn.execute(
        "SELECT * FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    return {
        "message":
            f"Item updated successfully by "
            f"{current_user['username']}",
        "item":
            {
                "id": updated["id"],
                "username": updated["username"],
                "name": updated["name"],
                "Umur": updated["umur"],
                "description": updated["description"],
                "price": updated["price"],
            },
    }
# DELETE
# WAJIB JWT
@app.delete("/items/{item_id}")
async def delete_item(
    item_id: int,
    current_user: dict =
        Depends(get_current_user)
):
    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM items WHERE id = %s", (item_id,)
    ).fetchone()
    conn.close()
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    conn = get_db()
    conn.execute("DELETE FROM items WHERE id = %s", (item_id,))
    conn.commit()
    conn.close()
    return {
        "message":
            f"Item deleted successfully by "
            f"{current_user['username']}",

        "deleted_item":
            {
                "id": existing["id"],
                "username": existing["username"],
                "name": existing["name"],
                "Umur": existing["umur"],
                "description": existing["description"],
                "price": existing["price"],
            },
    }

# CREATE TRANSACTION - JWT SUDAH LOGIN
@app.post("/transactions")
async def create_transaction(
    transaction: Transaction,
    current_user: dict = Depends(get_current_user),
):
    if transaction.type not in ("income", "expense"):
        raise HTTPException(
            status_code=400,
            detail="Type harus 'income' atau 'expense'",
        )
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO transactions (username, amount, type, category, month, description) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (
            current_user["username"],
            transaction.amount,
            transaction.type,
            transaction.category,
            transaction.month,
            transaction.description,
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    conn = get_db()
    created = conn.execute(
        "SELECT * FROM transactions WHERE id = %s", (new_id,)
    ).fetchone()
    conn.close()
    return {
        "message": f"Transaction {new_id} created successfully",
        "transaction": {
            "id": created["id"],
            "username": created["username"],
            "amount": created["amount"],
            "type": created["type"],
            "category": created["category"],
            "month": created["month"],
            "description": created["description"],
        },
    }

# READ - GET ALL TRANSACTIONS (FILTER BY MONTH)
@app.get("/transactions")
async def get_transactions(
    month: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    conn = get_db()
    if month:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE username = %s AND month = %s",
            (current_user["username"], month),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE username = %s",
            (current_user["username"],),
        ).fetchall()
    conn.close()
    user_transactions = [
        {
            "id": row["id"],
            "username": row["username"],
            "amount": row["amount"],
            "type": row["type"],
            "category": row["category"],
            "month": row["month"],
            "description": row["description"],
        }
        for row in rows
    ]
    return {
        "transactions": user_transactions,
    }

# SUMMARY - TOTAL INCOME VS EXPENSE PER BULAN + SPENDING PER CATEGORY
@app.get("/transactions/summary")
async def get_transaction_summary(
    month: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    conn = get_db()
    if month:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE username = %s AND month = %s",
            (current_user["username"], month),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE username = %s",
            (current_user["username"],),
        ).fetchall()
    conn.close()
    user_transactions = [
        {
            "id": row["id"],
            "username": row["username"],
            "amount": row["amount"],
            "type": row["type"],
            "category": row["category"],
            "month": row["month"],
            "description": row["description"],
        }
        for row in rows
    ]
    total_income = sum(
        tx["amount"] for tx in user_transactions if tx["type"] == "income"
    )
    total_expense = sum(
        tx["amount"] for tx in user_transactions if tx["type"] == "expense"
    )
    category_totals = {}
    for tx in user_transactions:
        if tx["type"] == "expense":
            category_totals[tx["category"]] = (
                category_totals.get(tx["category"], 0) + tx["amount"]
            )
    spending_per_category = [
        {"category": category, "amount": total}
        for category, total in category_totals.items()
    ]
    return {
        "month": month,
        "total_income": total_income,
        "total_expense": total_expense,
        "spending_per_category": spending_per_category,
    }

# UPDATE - PUT
@app.put("/transactions/{transaction_id}")
async def update_transaction(
    transaction_id: int,
    transaction: Transaction,
    current_user: dict = Depends(get_current_user),
):
    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM transactions WHERE id = %s",
        (transaction_id,),
    ).fetchone()
    conn.close()
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
        )
    if existing["username"] != current_user["username"]:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this transaction",
        )
    if transaction.type not in ("income", "expense"):
        raise HTTPException(
            status_code=400,
            detail="Type harus 'income' atau 'expense'",
        )
    conn = get_db()
    conn.execute(
        "UPDATE transactions SET amount = %s, type = %s, category = %s, month = %s, description = %s WHERE id = %s",
        (transaction.amount, transaction.type, transaction.category, transaction.month, transaction.description, transaction_id),
    )
    conn.commit()
    conn.close()
    conn = get_db()
    updated = conn.execute(
        "SELECT * FROM transactions WHERE id = %s", (transaction_id,)
    ).fetchone()
    conn.close()
    return {
        "message": f"Transaction {transaction_id} updated successfully",
        "transaction": {
            "id": updated["id"],
            "username": updated["username"],
            "amount": updated["amount"],
            "type": updated["type"],
            "category": updated["category"],
            "month": updated["month"],
            "description": updated["description"],
        },
    }

# DELETE
@app.delete("/transactions/{transaction_id}")
async def delete_transaction(
    transaction_id: int,
    current_user: dict = Depends(get_current_user),
):
    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM transactions WHERE id = %s",
        (transaction_id,),
    ).fetchone()
    conn.close()
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
        )
    if existing["username"] != current_user["username"]:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this transaction",
        )
    conn = get_db()
    conn.execute("DELETE FROM transactions WHERE id = %s", (transaction_id,))
    conn.commit()
    conn.close()
    return {
        "message": f"Transaction {transaction_id} deleted successfully",
        "deleted_transaction": {
            "id": existing["id"],
            "username": existing["username"],
            "amount": existing["amount"],
            "type": existing["type"],
            "category": existing["category"],
            "month": existing["month"],
            "description": existing["description"],
        },
    }

# SERVE FRONTEND STATIC
@app.get("/frontend")
async def frontend():
    return FileResponse(
        path="static/index.html",
        media_type="text/html",
    )

#pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt]