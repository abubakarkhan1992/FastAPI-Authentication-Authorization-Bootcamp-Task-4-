# JWT-Authenticated FastAPI Project

A production-ready FastAPI application with comprehensive JWT (JSON Web Token) authentication, password hashing, and protected endpoints.

## 🎯 Overview

This project demonstrates enterprise-grade authentication implementation for FastAPI applications including:

- ✅ **Secure Password Hashing** - Bcrypt with automatic salt generation
- ✅ **JWT Token Management** - Time-limited access tokens with HS256 algorithm
- ✅ **Bearer Token Authentication** - HTTP Bearer scheme validation
- ✅ **Protected Endpoints** - Role-based access control via FastAPI dependencies
- ✅ **Comprehensive Documentation** - Complete guides for development and production
- ✅ **Test Suite** - Automated testing with included test script

---

## 📁 Project Structure

```
project/
├── main.py                          # Updated API with JWT authentication
├── requirements.txt                 # Python dependencies
├── test_auth.py                     # Automated test suite
├── .env.example                     # Environment variables template
│
├── 📖 DOCUMENTATION
├── README.md                        # This file
├── QUICK_REFERENCE.md               # Quick lookup guide
├── AUTH_GUIDE.md                    # Comprehensive authentication guide
├── IMPLEMENTATION_SUMMARY.md        # What was implemented
├── ADVANCED_FEATURES.md             # Refresh tokens, RBAC, MFA, OAuth2
└── PRODUCTION_DEPLOYMENT.md         # Deployment & security hardening
```

---

## 🚀 Quick Start (5 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Server
```bash
uvicorn main:app --reload
```

### 3. Register a User
```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123"
  }'
```

### 4. Get Access Token
```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123"
  }'

# Response:
# {
#   "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
#   "token_type": "bearer",
#   "expires_in": 1800
# }
```

### 5. Access Protected Endpoints
```bash
curl -X GET http://localhost:8000/users \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 6. View Interactive API Docs
Open your browser: http://localhost:8000/docs

---

## 📚 Documentation Guide

### For Quick Answers
→ **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Endpoints, cURL examples, error codes

### For Understanding the Implementation
→ **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - What was changed and why

### For Complete Authentication Details
→ **[AUTH_GUIDE.md](AUTH_GUIDE.md)** - Full authentication system documentation

### For Production Deployment
→ **[PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md)** - Deployment steps & security hardening

### For Advanced Features
→ **[ADVANCED_FEATURES.md](ADVANCED_FEATURES.md)** - Refresh tokens, RBAC, MFA, OAuth2, etc.

---

## 🔐 Authentication Flow

```
┌─────────────────┐
│  User Registers │
└────────┬────────┘
         │ POST /users
         │ (name, email, password)
         ▼
┌──────────────────────────┐
│  Password Hashed (bcrypt)│
│  User Created            │
└────────┬─────────────────┘
         │
         │ User logs in
         │ POST /login
         │ (email, password)
         ▼
┌──────────────────────────┐
│  Password Verified       │
│  JWT Token Generated     │
│  (30 min expiry)         │
└────────┬─────────────────┘
         │
         │ Token returned to client
         │
         ▼
┌──────────────────────────┐
│  Client stores token     │
└────────┬─────────────────┘
         │
         │ Call protected endpoint
         │ Authorization: Bearer {token}
         ▼
┌──────────────────────────┐
│  Token validated         │
│  User ID extracted       │
│  Endpoint executed       │
└──────────────────────────┘
```

---

## 📊 Key Features

### Security Features

| Feature | Implementation | Details |
|---------|----------------|---------|
| **Password Hashing** | Bcrypt | 10 salt rounds, SHA256 |
| **Token Algorithm** | HS256 | HMAC-SHA256 |
| **Token Expiry** | 30 minutes | Configurable |
| **Bearer Scheme** | HTTPBearer | RFC 6750 compliant |
| **Error Responses** | 401 Unauthorized | Proper HTTP status codes |

### API Features

| Endpoint | Method | Auth | Status | Purpose |
|----------|--------|------|--------|---------|
| `/users` | POST | ❌ | 201 | Register new user |
| `/login` | POST | ❌ | 200 | Get access token |
| `/users` | GET | ✅ | 200 | List all users |
| `/users/{id}` | GET | ✅ | 200 | Get user details |
| `/users/{id}` | DELETE | ✅ | 200 | Delete user |
| `/users/{id}/analyse` | POST | ✅ | 201 | Analyze text |
| `/analyses` | GET | ✅ | 200 | List analyses |
| `/users/{id}/analyses/{id}` | GET | ✅ | 200 | Get analysis |

---

## 🛠️ Configuration

### Development (Default)

```python
SECRET_KEY = "development-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
```

### Production

Create `.env` file:
```bash
SECRET_KEY=<generate-with-openssl>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production
```

Generate SECRET_KEY:
```bash
openssl rand -hex 32
# Example: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6
```

---

## 🧪 Testing

### Using Included Test Script

```bash
python test_auth.py
```

This runs comprehensive tests:
- ✅ Protected endpoint access without token
- ✅ User registration
- ✅ Login and token generation
- ✅ Protected endpoint access with valid token
- ✅ Invalid credentials handling
- ✅ Password validation

### Manual Testing with cURL

```bash
# Register user
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","email":"alice@test.com","password":"Pass123"}'

# Login
TOKEN=$(curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@test.com","password":"Pass123"}' \
  | jq -r '.access_token')

# Use token
curl -X GET http://localhost:8000/users \
  -H "Authorization: Bearer $TOKEN"
```

### Using Swagger UI

1. Start server: `uvicorn main:app --reload`
2. Open: http://localhost:8000/docs
3. Click "Authorize" button
4. Enter: `Bearer your_token_here`
5. Test endpoints directly

---

## 🔑 Password Requirements

Your application enforces strong passwords:

- ✅ Minimum 8 characters
- ✅ At least 1 UPPERCASE letter
- ✅ At least 1 digit

**Valid Examples:**
- `SecurePass123`
- `MyPassword456`
- `TestPass789`

**Invalid Examples:**
- `password123` (no uppercase)
- `PASSWORD` (no digit)
- `Pass1` (too short)

---

## ⚠️ Security Checklist

Before production deployment:

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Enable HTTPS/TLS with valid certificate
- [ ] Set up database (upgrade from JSON files)
- [ ] Configure environment variables
- [ ] Setup rate limiting on `/login` endpoint
- [ ] Enable CORS for trusted origins only
- [ ] Configure logging and monitoring
- [ ] Implement token refresh mechanism
- [ ] Setup backup and disaster recovery
- [ ] Review OWASP Top 10

See [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) for complete checklist.

---

## 🐛 Troubleshooting

### "Not authenticated" error
→ Missing `Authorization: Bearer {token}` header

### "Invalid or expired token" error
→ Token has expired (30 min). Get a new one via `/login`

### "Invalid email or password" error
→ Check credentials spelling and password

### "ModuleNotFoundError" errors
```bash
pip install -r requirements.txt
```

### Token claims don't match
→ Verify `SECRET_KEY` is consistent across instances

See [AUTH_GUIDE.md](AUTH_GUIDE.md#troubleshooting) for more solutions.

---

## 🚀 Deployment

### Development
```bash
uvicorn main:app --reload
```

### Production with Gunicorn
```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Docker
```bash
docker build -t api:latest .
docker run -p 8000:8000 \
  -e SECRET_KEY="your-secret-key" \
  api:latest
```

See [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) for complete deployment guide with:
- Nginx reverse proxy setup
- SSL/TLS configuration
- Database migration
- Monitoring & logging
- Cloud platform deployment (AWS, DigitalOcean, Heroku)

---

## 📖 API Documentation

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### OpenAPI Schema
- **JSON**: http://localhost:8000/openapi.json

---

## 🎓 Learning Path

### Beginner
1. Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 5 minutes
2. Run [test_auth.py](test_auth.py) - 2 minutes
3. Try cURL examples - 10 minutes

### Intermediate
1. Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 15 minutes
2. Review [main.py](main.py) code - 20 minutes
3. Read [AUTH_GUIDE.md](AUTH_GUIDE.md) - 30 minutes

### Advanced
1. Read [ADVANCED_FEATURES.md](ADVANCED_FEATURES.md) - 45 minutes
2. Read [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) - 60 minutes
3. Implement advanced features (refresh tokens, RBAC, etc.)

---

## 💡 Example Use Cases

### Web Application (React/Vue)
```javascript
// Login
const res = await fetch('/api/login', {
  method: 'POST',
  body: JSON.stringify({email, password})
});
const {access_token} = await res.json();

// Store token
localStorage.setItem('token', access_token);

// API calls
fetch('/api/users', {
  headers: {Authorization: `Bearer ${token}`}
});
```

### Mobile Application
```swift
// Store token in Keychain
Keychain.store(token, forKey: "api_token")

// Use in requests
var request = URLRequest(url: url)
let token = Keychain.retrieve(forKey: "api_token")
request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
```

### Python Client
```python
import requests

token = requests.post('/login', json={...}).json()['access_token']
headers = {'Authorization': f'Bearer {token}'}
response = requests.get('/users', headers=headers)
```

---

## 🤝 Contributing

To extend this project:

1. Review [ADVANCED_FEATURES.md](ADVANCED_FEATURES.md) for implementation examples
2. Update requirements.txt with new dependencies
3. Test thoroughly with [test_auth.py](test_auth.py)
4. Update documentation
5. Follow security best practices

---

## 📝 License

This project is provided as-is for educational and development purposes.

---

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **JWT (RFC 7519)**: https://tools.ietf.org/html/rfc7519
- **OAuth 2.0 (RFC 6749)**: https://tools.ietf.org/html/rfc6749
- **OWASP Security Guidelines**: https://owasp.org/
- **Passlib Documentation**: https://passlib.readthedocs.io/

---

## 🆘 Support

### Issue? Check:
1. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Common issues
2. [AUTH_GUIDE.md](AUTH_GUIDE.md#troubleshooting) - Detailed troubleshooting
3. [test_auth.py](test_auth.py) - Run tests to verify setup
4. FastAPI docs: https://fastapi.tiangolo.com/tutorial/security/

---

## ✨ What's New

### This Implementation Includes

**Core Features:**
- JWT token generation and validation
- Bcrypt password hashing
- Bearer token authentication
- Protected endpoint decorators
- Proper HTTP status codes (401, 403, 429)

**Documentation:**
- Quick reference guide
- Comprehensive auth guide
- Implementation summary
- Production deployment guide
- Advanced features guide

**Testing:**
- Automated test suite
- cURL examples
- Swagger UI integration

**Security:**
- Password validation rules
- Token expiry (30 minutes)
- HTTPS/TLS recommendations
- OWASP best practices
- Production checklist

---

## 🎯 Next Steps

1. **Start with**: [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
2. **Test with**: `python test_auth.py`
3. **Learn from**: [AUTH_GUIDE.md](AUTH_GUIDE.md)
4. **Deploy with**: [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md)
5. **Extend with**: [ADVANCED_FEATURES.md](ADVANCED_FEATURES.md)

---

**Ready to authenticate? Start with the Quick Reference! 🚀**
