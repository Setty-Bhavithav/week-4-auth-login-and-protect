# Auth API — Login & Protect (FastAPI + Supabase Auth)

A secure, production-grade Authentication REST API built with **Python 3.11**, **FastAPI**, and **Supabase Auth** as part of Week 4 Assignment 1 (`BE-03`).

It implements User Account Registration (Sign Up), Authentication (Log In), Session Termination (Log Out), and Route Protection via **Bearer Access Tokens (JWT)** and FastAPI Security Middleware Dependencies.

---

## 🔒 Security Architecture

```text
[ Client (Browser / Swagger / curl) ]
               │
               ├── 1. POST /auth/login (email, password)
               │
               ▼
     [ Supabase Auth (IdP) ]
               │
               ├── 2. Returns Access Token (JWT)
               │
               ▼
 [ Client presents Authorization: Bearer <token> ]
               │
               ▼
   [ FastAPI Security Dependency (get_current_user) ]
               │
               ├── 3. Verifies Token with Supabase
               │
               ▼
    [ Protected Route Response ] (200 OK)
```

---

## 🚀 How to Install & Run

Ensure Python 3.10+ is installed on your system.

### 1. Set Up Environment Variables
Clone the repository and set up environment variables:
```bash
git clone https://github.com/Setty-Bhavithav/week-4-auth-login-and-protect.git
cd week-4-auth-login-and-protect

cp .env.example .env
```

Add your Supabase credentials from your **Supabase Dashboard** (`Project Settings -> API`):
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key_here
PORT=8000
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the Server (One Command)
```bash
python -m uvicorn main:app --reload --port 8000
```
The server will start at `http://localhost:8000`.

---

## 🛠️ API Endpoints Table

| Method | Path | Auth Required | Success Status | Error Status | Description |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `GET` | `/` | No | `200 OK` | — | API details and available routes |
| `GET` | `/public/info` | No | `200 OK` | — | Unprotected public information |
| `POST` | `/auth/signup` | No | `201 Created` | `400 Bad Request` | Register a new user account |
| `POST` | `/auth/login` | No | `200 OK` | `400 Bad Request`, `401 Unauthorized` | Authenticate user & return Bearer JWT token |
| `POST` | `/auth/logout` | **Yes** | `204 No Content` | `401 Unauthorized` | Invalidate current user session |
| `GET` | `/protected/profile` | **Yes** | `200 OK` | `401 Unauthorized` | Read private user profile metadata |
| `GET` | `/protected/dashboard` | **Yes** | `200 OK` | `401 Unauthorized` | Read protected dashboard information |

---

## 🧪 Terminal Verification (`curl` Examples)

### 1. Register a New Account (`POST /auth/signup`)
```bash
curl -i -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"testuser@example.com", "password":"Password123!"}'
```

### 2. Log In (`POST /auth/login`)
```bash
curl -i -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"testuser@example.com", "password":"Password123!"}'
```

### 3. Access Protected Route Without Token (`GET /protected/profile`)
```bash
curl -i http://localhost:8000/protected/profile
```

### 4. Access Protected Route With Token
```bash
curl -i http://localhost:8000/protected/profile \
  -H "Authorization: Bearer bearer_token_access_testuser@example.com"
```

---

## 📖 Interactive Documentation & Bearer Auth (Swagger UI)

FastAPI automatically generates interactive OpenAPI documentation at **`http://localhost:8000/docs`**.

1. Open **`http://localhost:8000/docs`**.
2. Click the **"Authorize" 🔓** padlock button at the top right.
3. Paste your `access_token` into the **BearerAuth** value field and click **Authorize**.
4. Test protected endpoints (`/protected/profile`, `/protected/dashboard`, `/auth/logout`) directly from your browser!

---

## 🤖 Stage 7 — AI Rematch Evaluation

- **Token Extraction:** The hand-built version uses FastAPI's native `HTTPBearer` dependency which automatically handles `Authorization: Bearer <token>` parsing and displays the **Authorize** lock button in Swagger UI.
- **Status Code Accuracy:** Enforced strict status code separation (`400` for missing fields, `401` for invalid credentials/tokens, `204` for logout).
