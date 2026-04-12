# LrFastAPI

A FastAPI-based backend for uploading and managing media posts with ImageKit integration and JWT authentication.

---

## Tech Stack

- **FastAPI** - Web framework
- **FastAPI Users** - Authentication (JWT)
- **SQLAlchemy (async)** - ORM
- **SQLite + aiosqlite** - Database (dev)
- **ImageKit** - Media storage & CDN
- **Uvicorn** - ASGI server
- **uv** - Package manager

---

## Project Structure

```
LrfastAPI/
├── app/
│   ├── __init__.py
│   ├── app.py          # FastAPI app, routes
│   ├── db.py           # Database models, session
│   ├── users.py        # Auth, UserManager, JWT
│   ├── images.py       # ImageKit client
│   └── schemas.py      # Pydantic schemas
├── main.py             # Uvicorn entry point
├── .env                # Environment variables (never commit)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repo
```bash
git clone <repo-url>
cd LrfastAPI
```

### 2. Create virtual environment
```bash
uv venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
uv pip install fastapi uvicorn imagekitio python-dotenv sqlalchemy aiosqlite "fastapi-users[sqlalchemy]"
```

### 4. Create `.env` file
```env
IMAGEKIT_PRIVATE_KEY=your_private_key_here
IMAGEKIT_PUBLIC_KEY=your_public_key_here
IMAGEKIT_URL_ENDPOINT=https://ik.imagekit.io/your_imagekit_id
SECRET_KEY=your_jwt_secret_key
```

### 5. Run the app
```bash
uv run python main.py
uvicorn app.app:app --host 127.0.0.1 --port 8000 --reload

```

App runs at: **http://127.0.0.1:8000**

---

## API Docs

Auto-generated Swagger UI available at:  
**http://127.0.0.1:8000/docs**

ReDoc available at:  
**http://127.0.0.1:8000/redoc**

---

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/jwt/login` | Login, get JWT token |
| POST | `/auth/jwt/logout` | Logout |
| POST | `/auth/forgot-password` | Forgot password |
| POST | `/auth/reset-password` | Reset password |
| POST | `/auth/request-verify-token` | Request verification |
| POST | `/auth/verify` | Verify email |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get current user |
| PATCH | `/users/me` | Update current user |

### Posts
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload` | Upload image/video post |
| GET | `/feed` | Get latest 10 posts |
| DELETE | `/posts/{post_id}` | Delete own post |

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `IMAGEKIT_PRIVATE_KEY` | ImageKit private API key |
| `IMAGEKIT_PUBLIC_KEY` | ImageKit public API key |
| `IMAGEKIT_URL_ENDPOINT` | ImageKit URL endpoint |
| `SECRET_KEY` | JWT secret key |

---

## Notes

- SQLite is used for development. For production, switch to PostgreSQL.
- JWT tokens expire after **1 hour**.
- Only the post owner can delete their post.
- ImageKit stores all uploaded media files.

---

## License

MIT
