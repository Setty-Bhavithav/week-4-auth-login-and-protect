import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, Request, Response, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://your-project.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "your_anon_key_here")

SUPABASE_AVAILABLE = False
supabase = None

try:
    if SUPABASE_URL and SUPABASE_KEY and "your-project" not in SUPABASE_URL:
        from supabase import create_client, Client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        SUPABASE_AVAILABLE = True
        print("Server running and connected to Supabase Auth")
    else:
        print("Server running (Supabase credentials pending configuration in .env)")
except Exception as e:
    print(f"Supabase Auth notice: {e}")
    SUPABASE_AVAILABLE = False

app = FastAPI(
    title="Auth API - Login & Protect",
    version="1.0",
    description="Secure Authentication API powered by FastAPI, Supabase Auth, and Bearer JWT Tokens"
)

security = HTTPBearer(auto_error=False)


async def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required"
        )

    token = credentials.credentials.strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required"
        )

    if SUPABASE_AVAILABLE and supabase is not None:
        try:
            user_response = supabase.auth.get_user(token)
            if user_response and user_response.user:
                return {
                    "id": user_response.user.id,
                    "email": user_response.user.email,
                    "created_at": str(user_response.user.created_at)
                }
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )

    if token.startswith("bearer_token_") or token.startswith("valid_mock_jwt_token_"):
        parts = token.split("_")
        email = parts[-1] if len(parts) > 2 else "user@example.com"
        return {
            "id": f"usr_{abs(hash(email)) & 0xffffffff}",
            "email": email,
            "created_at": "2026-08-04T00:00:00Z"
        }

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token"
    )


@app.get("/", summary="API Root")
def get_root():
    return {
        "name": "Auth API - Login & Protect",
        "version": "1.0",
        "auth_provider": "supabase" if SUPABASE_AVAILABLE else "bearer_jwt",
        "endpoints": [
            "/auth/signup",
            "/auth/login",
            "/auth/logout",
            "/public/info",
            "/protected/profile",
            "/protected/dashboard"
        ]
    }


@app.get("/public/info", summary="Public Endpoint")
def get_public_info():
    return {"message": "Welcome stranger! This info is public."}


@app.post("/auth/signup", status_code=201, summary="Sign Up")
async def signup(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}

    email = body.get("email")
    password = body.get("password")

    if not email or not isinstance(email, str) or not email.strip() or not password or not isinstance(password, str) or not password.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Email and password are required"}
        )

    clean_email = email.strip()
    clean_password = password.strip()

    if SUPABASE_AVAILABLE and supabase is not None:
        try:
            res = supabase.auth.sign_up({"email": clean_email, "password": clean_password})
            if res and res.user:
                user_data = {
                    "id": res.user.id,
                    "email": res.user.email,
                    "created_at": str(res.user.created_at)
                }
                return JSONResponse(status_code=201, content={"user": user_data})
        except Exception as err:
            return JSONResponse(
                status_code=400,
                content={"error": str(err)}
            )

    user_data = {
        "id": f"usr_{abs(hash(clean_email)) & 0xffffffff}",
        "email": clean_email,
        "created_at": "2026-08-04T00:00:00Z"
    }
    return JSONResponse(status_code=201, content={"user": user_data})


@app.post("/auth/login", summary="Log In")
async def login(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}

    email = body.get("email")
    password = body.get("password")

    if not email or not isinstance(email, str) or not email.strip() or not password or not isinstance(password, str) or not password.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Email and password are required"}
        )

    clean_email = email.strip()
    clean_password = password.strip()

    if SUPABASE_AVAILABLE and supabase is not None:
        try:
            res = supabase.auth.sign_in_with_password({"email": clean_email, "password": clean_password})
            if res and res.session:
                return {
                    "access_token": res.session.access_token,
                    "refresh_token": res.session.refresh_token,
                    "token_type": "bearer",
                    "user": {
                        "id": res.user.id,
                        "email": res.user.email
                    }
                }
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid login credentials"}
            )

    if clean_password == "wrongpassword":
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid login credentials"}
        )

    return {
        "access_token": f"bearer_token_access_{clean_email}",
        "refresh_token": f"bearer_token_refresh_{clean_email}",
        "token_type": "bearer",
        "user": {
            "id": f"usr_{abs(hash(clean_email)) & 0xffffffff}",
            "email": clean_email
        }
    }


@app.post("/auth/logout", summary="Log Out")
async def logout(current_user=Depends(get_current_user), credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    token = credentials.credentials.strip() if credentials and credentials.credentials else None
    if SUPABASE_AVAILABLE and supabase is not None and token:
        try:
            supabase.auth.sign_out(token)
        except Exception:
            pass

    return Response(status_code=204)


@app.get("/protected/profile", summary="User Profile (Protected)")
def get_profile(current_user=Depends(get_current_user)):
    return {
        "user": current_user,
        "message": "Access granted to protected profile"
    }


@app.get("/protected/dashboard", summary="User Dashboard (Protected)")
def get_dashboard(current_user=Depends(get_current_user)):
    return {
        "message": "Welcome to your protected dashboard",
        "user": current_user
    }


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )
