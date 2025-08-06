# FastAPI Supabase User API

A comprehensive user management API built with FastAPI and Supabase, featuring complete CRUD operations, authentication, and proper error handling.

## Features

- ✅ Complete CRUD operations for users
- ✅ User authentication with email/password
- ✅ Password hashing for security
- ✅ Input validation with Pydantic
- ✅ Pagination support
- ✅ Proper HTTP status codes
- ✅ Comprehensive error handling
- ✅ Email validation
- ✅ Active/inactive user filtering
- ✅ Role-based access control (admin, tenant, user)
- ✅ CORS enabled for all origins
- ✅ Cross-origin requests allowed
- ✅ Token-based authentication with 5-minute expiration
- ✅ Automatic logout on token expiration

## Setup

### Prerequisites

- Python 3.8+
- Supabase account and project

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fastapi-supabase
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root directory:
```env
PROJECT_NAME=FastAPI User API
PROJECT_VERSION=1.0.0
PORT=8000
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
```

5. Set up your Supabase database table:
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index for email lookups
CREATE INDEX idx_users_email ON users(email);
```

### Running the Application

```bash
uvicorn app.main:app --reload --port 5001
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, you can access:
- Interactive API docs: `http://localhost:8000/docs`
- ReDoc documentation: `http://localhost:8000/redoc`

## API Endpoints

### User Management

#### Create User
```http
POST /api/v1/users/
Content-Type: application/json

{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepassword123",
    "is_active": true
}
```

#### Get All Users (Paginated)
```http
GET /api/v1/users/?page=1&per_page=10&is_active=true
```

#### Get User by ID
```http
GET /api/v1/users/{user_id}
```

#### Get User by Email
```http
GET /api/v1/users/email/{email}
```

#### Update User
```http
PUT /api/v1/users/{user_id}
Content-Type: application/json

{
    "name": "John Smith",
    "email": "johnsmith@example.com"
}
```

#### Partial Update User
```http
PATCH /api/v1/users/{user_id}
Content-Type: application/json

{
    "is_active": false
}
```

#### Delete User
```http
DELETE /api/v1/users/{user_id}
```

#### Get Users by Role
```http
GET /api/v1/users/role/{role}?page=1&per_page=10
```

#### Update User Role
```http
PATCH /api/v1/users/{user_id}/role?role=admin
```

### Authentication

#### Login User
```http
POST /api/v1/users/authenticate
Content-Type: application/json

{
    "email": "john@example.com",
    "password": "securepassword123"
}
```

**Response:**
```json
{
    "user": {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "is_active": true,
        "role": "user",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    },
    "token": "token_1704067200_abc123def456",
    "expires_at": 1704067500
}
```

### Token Management
- **Expiration**: Tokens expire after 5 minutes
- **Auto-logout**: Users are automatically logged out when tokens expire
- **Countdown**: Frontend displays a countdown timer showing token expiration time
- **Refresh**: In a production environment, implement token refresh mechanism

### Using Tokens
Include the token in the Authorization header for authenticated requests:

```http
Authorization: Bearer your_token_here
```
```

## Response Examples

### User Response
```json
{
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
}
```

### User List Response
```json
{
    "users": [
        {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
            "is_active": true,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:30:00Z"
        }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
}
```

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- `400 Bad Request`: Invalid input data
- `401 Unauthorized`: Invalid credentials
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Example error response:
```json
{
    "detail": "User with this email already exists"
}
```

## Role-Based Access Control

The system supports three user roles with different permissions:

### Role Hierarchy
- **Admin**: Full system access, can manage all users and roles
- **Tenant**: Can manage their own tenant's users and projects
- **User**: Basic access to assigned projects and tasks

### Role Permissions
- **Admin**: User management, role updates, system-wide access
- **Tenant**: Project management, user management within tenant
- **User**: Project access, task management, profile updates

## Validation Rules

- **Name**: 1-100 characters
- **Email**: Valid email format, unique
- **Password**: Minimum 8 characters
- **Role**: Must be one of: admin, tenant, user
- **Page**: Minimum 1
- **Per Page**: 1-100 items

## Security Features

- Password hashing using SHA-256
- Email uniqueness validation
- Input sanitization and validation
- Proper error handling without exposing sensitive information

## CORS Configuration

The backend is configured to allow requests from all origins (`*`) to support frontend development and testing:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)
```

**Note**: For production, you should restrict `allow_origins` to specific domains for security.

## Development

### Project Structure
```
fastapi-supabase/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── routes/
│   │       │   └── user.py
│   │       └── __init__.py
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   ├── schemas/
│   │   └── user.py
│   ├── services/
│   │   └── user_service.py
│   └── main.py
├── requirements.txt
└── README.md
```

### Adding New Features

1. **New Schema**: Add to `app/schemas/`
2. **New Service**: Add to `app/services/`
3. **New Route**: Add to `app/api/v1/routes/`
4. **Update Router**: Include in `app/api/v1/__init__.py`

## Testing

You can test the API using the interactive documentation at `/docs` or using tools like curl, Postman, or any HTTP client.

## License

This project is licensed under the MIT License.