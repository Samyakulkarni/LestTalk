# LestTalk 💬

**LestTalk** is an online talking platform built with FastAPI and JWT authentication. This project provides a robust backend API for user authentication, role-based access control, and secure communication features.

## 🚀 Features

- **JWT Authentication**: Secure user authentication with JSON Web Tokens
- **Role-Based Access Control**: User roles and permissions management
- **RESTful API**: Clean and well-documented API endpoints
- **MySQL Database**: Reliable data persistence with SQLAlchemy ORM
- **Password Security**: Bcrypt hashing for secure password storage
- **CORS Support**: Cross-origin resource sharing for frontend integration
- **Email Validation**: Built-in email validation for user registration

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: Bcrypt
- **Validation**: Pydantic schemas
- **Environment**: Python-dotenv for configuration

## 📋 Prerequisites

Before running this project, make sure you have the following installed:

- Python 3.8+
- MySQL Server
- pip (Python package manager)

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Samyakulkarni/LestTalk.git
cd LestTalk
```

### 2. Set Up Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
cd LetsTalk-fastapi-backend
pip install -r requirements.txt
```

### 4. Database Setup

1. Create a MySQL database named `lets_talk_db`
2. Update the database configuration in `.env` file

### 5. Environment Configuration

Create or update the `.env` file in the `LetsTalk-fastapi-backend` directory:

```env
# MySQL Database Connection
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/lets_talk_db

# JWT Secret Key (generate a secure key)
SECRET_KEY=your-secret-key-here

# Token Expiration Time (in minutes)
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Frontend Origin (for CORS)
FRONTEND_ORIGIN=http://localhost:3000
```

### 6. Run the Application

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, you can access:

- **Interactive API Docs (Swagger)**: `http://localhost:8000/docs`
- **Alternative API Docs (ReDoc)**: `http://localhost:8000/redoc`

## 🔐 Authentication Endpoints

### User Registration
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "role_id": "optional-role-id"
}
```

### User Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Token Verification
```http
POST /api/auth/verify
Content-Type: application/json

{
  "token": "your-jwt-token-here"
}
```

### Get Current User
```http
GET /api/auth/me
Authorization: Bearer your-jwt-token-here
```

## 👤 User Management Endpoints

### Get User by ID
```http
GET /api/users/{user_id}
```

### Verify Bearer Token
```http
GET /api/auth/verify-bearer
Authorization: Bearer your-jwt-token-here
```

## 🏗️ Project Structure

```
LestTalk/
├── LetsTalk-fastapi-backend/
│   ├── app/
│   │   ├── controllers/
│   │   │   ├── user_controller.py    # User authentication endpoints
│   │   │   └── role_controller.py    # Role management endpoints
│   │   ├── core/
│   │   │   ├── auth.py              # JWT authentication logic
│   │   │   └── config.py            # Application configuration
│   │   ├── repositories/
│   │   │   └── user_repository.py   # Database operations
│   │   ├── services/
│   │   │   └── user_service.py      # Business logic
│   │   ├── database.py              # Database connection
│   │   ├── models.py                # SQLAlchemy models
│   │   └── schemas.py               # Pydantic schemas
│   ├── main.py                      # FastAPI application entry point
│   ├── requirements.txt             # Python dependencies
│   └── .env                         # Environment variables
└── README.md                        # Project documentation
```

## 🔧 Development

### Running in Development Mode

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Database Migrations

The application automatically creates tables on startup. For production, consider using Alembic for database migrations.

## 🧪 Testing

To test the API endpoints, you can use:

1. **Swagger UI**: Visit `http://localhost:8000/docs`
2. **Postman**: Import the API endpoints
3. **curl**: Command-line testing

### Example curl commands:

```bash
# Register a new user
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'

# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

## 🔒 Security Features

- **Password Hashing**: Uses bcrypt for secure password storage
- **JWT Tokens**: Stateless authentication with configurable expiration
- **Input Validation**: Pydantic schemas for request/response validation
- **CORS Protection**: Configurable cross-origin resource sharing
- **Role-Based Access**: User roles and permissions system

## 🌐 CORS Configuration

The application is configured to accept requests from `http://localhost:3000` by default. Update the `FRONTEND_ORIGIN` in your `.env` file to match your frontend application URL.

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | MySQL database connection string | Required |
| `SECRET_KEY` | JWT signing secret key | Required |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | 60 |
| `FRONTEND_ORIGIN` | Allowed CORS origin | http://localhost:3000 |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Author

**Samya Kulkarni**
- GitHub: [@Samyakulkarni](https://github.com/Samyakulkarni)

## 🐛 Issues & Support

If you encounter any issues or have questions, please [open an issue](https://github.com/Samyakulkarni/LestTalk/issues) on GitHub.

---

**Happy Coding! 🚀** 
