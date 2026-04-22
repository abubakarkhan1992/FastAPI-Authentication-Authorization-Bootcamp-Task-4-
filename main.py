import json
import re
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, field_validator
from passlib.context import CryptContext
from jose import JWTError, jwt

# ── Security configuration ────────────────────────────────────────────────────
SECRET_KEY = "817ebc1ae3e2589d085d5ace7129e65f940c3abe4d0aa70fc4a343531078af74"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# ── Single-file JSON stores ───────────────────────────────────────────────────
USERS_FILE    = Path("users.db")      # one plain JSON file
ANALYSES_FILE = Path("analysis.db")   # one plain JSON file


# ── JSON persistence helpers ──────────────────────────────────────────────────
def _read(path: Path) -> dict:
    """Read JSON from file; return empty dict if file doesn't exist yet."""
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}

def _write(path: Path, data: dict) -> None:
    """Write dict to file as pretty JSON."""
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ── Password hashing helpers ───────────────────────────────────────────────────
def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ── JWT token helpers ──────────────────────────────────────────────────────────
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> str:
    """Verify JWT token and return the user_id.
    
    Raises HTTPException with 401 status if token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user_id
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ── Dependency injection for protected routes ──────────────────────────────────
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Extract and validate the JWT token from the Bearer header.
    
    Returns the user_id if valid, raises 401 otherwise.
    """
    token = credentials.credentials
    return verify_token(token)


# ── Sequential ID generators ──────────────────────────────────────────────────
def next_user_id(users: dict) -> str:
    """usr-001, usr-002, …"""
    if not users:
        return "usr-001"
    nums = [int(k.split("-")[1]) for k in users if k.startswith("usr-")]
    return f"usr-{(max(nums) + 1):03d}"

def next_analysis_id(analyses_list: list) -> str:
    """anl-001, anl-002, …  scoped to the list passed in."""
    if not analyses_list:
        return "anl-001"
    nums = [int(r["analysis_id"].split("-")[1]) for r in analyses_list
            if r.get("analysis_id", "").startswith("anl-")]
    return f"anl-{(max(nums) + 1):03d}"


# ── App startup ───────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create files with empty JSON objects if they don't exist yet
    if not USERS_FILE.exists():
        _write(USERS_FILE, {})
    if not ANALYSES_FILE.exists():
        _write(ANALYSES_FILE, {})
    print(f"✅  Stores ready:  {USERS_FILE}  |  {ANALYSES_FILE}")
    yield

app = FastAPI(title="User Management + Text Analysis API", lifespan=lifespan)


# ── Schemas ───────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be blank")
        return v.strip()

    @field_validator("password")
    @classmethod
    def password_strong(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("password must contain at least one digit")
        return v


class UserLogin(BaseModel):
    """Login credentials."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UserResponse(BaseModel):
    """User response (without password hash)."""
    id: str
    name: str
    email: str
    created_at: str


class TextInput(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text must not be empty")
        if len(v) > 200:
            raise ValueError("text must not exceed 200 characters")
        return v


# ── Business-logic helpers ────────────────────────────────────────────────────
def get_user_or_404(user_id: str) -> dict:
    users = _read(USERS_FILE)
    if user_id not in users:
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")
    return users[user_id]


def analyse_text(text: str) -> dict:
    uppercase_chars = [ch for ch in text if ch.isupper()]
    special_chars   = re.findall(r"[^a-zA-Z0-9\s]", text)
    return {
        "word_count": len(text.split()),
        "uppercase_usage": {
            "count":      len(uppercase_chars),
            "characters": list(set(uppercase_chars)),
        },
        "special_characters": {
            "count":      len(special_chars),
            "characters": list(set(special_chars)),
        },
    }


# ── User endpoints ────────────────────────────────────────────────────────────
@app.post("/users", status_code=201)
def create_user(payload: UserCreate):
    users = _read(USERS_FILE)

    # Duplicate-email guard
    for u in users.values():
        if u["email"] == payload.email:
            raise HTTPException(status_code=409, detail="Email already registered")

    user_id = next_user_id(users)
    user = {
        "id":         user_id,
        "name":       payload.name,
        "email":      payload.email,
        "password_hash": hash_password(payload.password),  # Store hashed password
        "created_at": datetime.utcnow().isoformat(),
    }
    users[user_id] = user
    _write(USERS_FILE, users)               # persisted → users.db

    analyses = _read(ANALYSES_FILE)
    analyses[user_id] = []
    _write(ANALYSES_FILE, analyses)         # persisted → analysis.db

    return {
        "message": "User created successfully",
        "user": UserResponse(
            id=user["id"],
            name=user["name"],
            email=user["email"],
            created_at=user["created_at"]
        )
    }


@app.post("/login", status_code=200)
def login(payload: UserLogin) -> TokenResponse:
    """Authenticate user with email and password, return JWT access token."""
    users = _read(USERS_FILE)
    
    # Find user by email
    user = None
    for u in users.values():
        if u["email"] == payload.email:
            user = u
            break
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["id"]},
        expires_delta=access_token_expires
    )
    
    return TokenResponse(
        access_token=access_token,
        expires_in=int(access_token_expires.total_seconds())
    )


@app.get("/users", status_code=200)
def get_all_users(
    limit: int = 10,
    offset: int = 0,
    sort: str = "asc",
    current_user: str = Depends(get_current_user)
):
    # 🔒 Validation
    if limit <= 0:
        raise HTTPException(status_code=400, detail="Bad Request! limit must be positive")
    if offset < 0:
        raise HTTPException(status_code=400, detail="Bad Request! offset must be non-negative")
    if sort not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Bad Request! sorting must be 'asc' or 'desc'")

    users_db = _read(USERS_FILE)
    users = list(users_db.values())

    # 🔃 Sorting by user_id
    users.sort(key=lambda x: x["id"], reverse=(sort == "desc"))

    total = len(users)

    # 📄 Pagination
    paginated_users = users[offset: offset + limit]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "users": paginated_users
    }


@app.get("/users/{user_id}", status_code=200)
def get_user(user_id: str, current_user: str = Depends(get_current_user)):
    return get_user_or_404(user_id)


@app.delete("/users/{user_id}", status_code=200)
def delete_user(user_id: str, current_user: str = Depends(get_current_user)):
    get_user_or_404(user_id)               # raises 404 if missing

    users = _read(USERS_FILE)
    del users[user_id]
    _write(USERS_FILE, users)

    analyses = _read(ANALYSES_FILE)
    analyses.pop(user_id, None)
    _write(ANALYSES_FILE, analyses)

    return {"message": f"User '{user_id}' deleted successfully"}


# ── Text-analysis endpoints ───────────────────────────────────────────────────
@app.post("/users/{user_id}/analyse", status_code=201)
def analyse_user_text(user_id: str, payload: TextInput, current_user: str = Depends(get_current_user)):
    get_user_or_404(user_id)

    analyses = _read(ANALYSES_FILE)
    user_analyses = analyses.get(user_id, [])

    record = {
        "analysis_id": next_analysis_id(user_analyses),
        "user_id":     user_id,
        "text":        payload.text,
        "analysed_at": datetime.utcnow().isoformat(),
        **analyse_text(payload.text),
    }
    user_analyses.append(record)
    analyses[user_id] = user_analyses
    _write(ANALYSES_FILE, analyses)         # persisted → analysis.db

    return {"message": "Text analysed successfully", "analysis": record}


@app.get("/analyses", status_code=200)
def get_all_analyses(
    limit: int = 10,
    offset: int = 0,
    sort: str = "asc",
    min_words: int = 10,
    current_user: str = Depends(get_current_user)
):
    # 🔒 Validation
    if limit <= 0:
        raise HTTPException(status_code=400, detail="limit must be positive")
    if offset < 0:
        raise HTTPException(status_code=400, detail="offset must be non-negative")
    if sort not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="sort must be 'asc' or 'desc'")
    if min_words < 0:
        raise HTTPException(status_code=400, detail="min_words must be non-negative")

    # 📥 Get ALL analyses from ALL users
    all_analyses = []
    adb = _read(ANALYSES_FILE)
    for user_analyses in adb.values():
        all_analyses.extend(user_analyses)

    # 🔍 Filtering FIRST
    filtered = [
        a for a in all_analyses
        if a["word_count"] >= min_words
    ]

    # 🔃 Sorting
    filtered.sort(
        key=lambda x: x["analysis_id"],
        reverse=(sort == "desc")
    )

    total = len(filtered)

    # 📄 Pagination LAST
    paginated = filtered[offset: offset + limit]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "analyses": paginated
    }


@app.get("/users/{user_id}/analyses/{analysis_id}", status_code=200)
def get_single_analysis(user_id: str, analysis_id: str, current_user: str = Depends(get_current_user)):
    get_user_or_404(user_id)
    analyses = _read(ANALYSES_FILE)
    for record in analyses.get(user_id, []):
        if record["analysis_id"] == analysis_id:
            return record
    raise HTTPException(status_code=404, detail=f"Analysis '{analysis_id}' not found")
