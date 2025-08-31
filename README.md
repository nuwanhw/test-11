# FastAPI MongoDB API

A dynamic FastAPI REST API with MongoDB integration that provides CRUD operations for any entity/collection.

## Features

- **Dynamic Entity Support**: Work with any MongoDB collection via `/{entity}` endpoints
- **Full CRUD Operations**: Create, Read, Update, Delete documents
- **Advanced Filtering**: Dynamic query parameter filtering with automatic type conversion
- **Authentication**: User login with HttpOnly cookies
- **CORS Enabled**: Ready for frontend integration
- **MongoDB Atlas Integration**: Cloud-hosted database

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/{entity}` | Fetch all documents in collection |
| `GET` | `/{entity}/id/{item_id}` | Fetch document by ObjectId |
| `POST` | `/{entity}` | Save new document |
| `PUT` | `/{entity}/{item_id}` | Update existing document |
| `GET` | `/{entity}/filter` | Filter documents by query parameters |
| `DELETE` | `/{entity}/{item_id}` | Delete document by ObjectId |
| `POST` | `/auth/login` | User authentication |

## Filter Endpoint Features

The `/filter` endpoint automatically converts query parameters:
- `"true"/"false"` → boolean
- Integers → int
- Floats → float
- Others → string
- `_id` remains as string (not converted to ObjectId)

**Example**: `/products/filter?category=electronics&price=999.99&inStock=true`

## Authentication

Login with username and password:
```json
{
  "username": "your_username",
  "password": "your_password"
}
```

Returns user object and sets HttpOnly cookie `session_user`.

## Local Development

### Prerequisites
- Python 3.8+
- MongoDB Atlas account

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/nuwanhw/test-11.git
   cd test-11
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the API**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

### API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## GitHub Setup

1. **Initialize git repository** (if not already done)
   ```bash
   git init
   ```

2. **Set remote origin**
   ```bash
   git remote set-url origin https://github.com/nuwanhw/test-11.git
   ```

3. **Stage and commit files**
   ```bash
   git add .
   git commit -m "Initial commit from Cursor AI"
   ```

4. **Push to GitHub**
   ```bash
   git branch -M main
   git push -u origin main
   ```

## Render Deployment

1. **Connect your GitHub repository** to Render
2. **Create a new Web Service**
3. **Configure the service**:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`
   - **Environment Variables**: 
     - `PORT`: Render will set this automatically
4. **Deploy**

## Environment Variables

The API uses these MongoDB connection details:
- **MONGODB_URI**: MongoDB Atlas connection string
- **MONGODB_DB**: Database name (`fastapi_mongo_api`)

## Example Usage

### Create a Product
```bash
curl -X POST "http://localhost:8000/products" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99, "category": "electronics"}'
```

### Get All Products
```bash
curl "http://localhost:8000/products"
```

### Filter Products
```bash
curl "http://localhost:8000/products/filter?category=electronics&price=999.99"
```

### Update Product
```bash
curl -X PUT "http://localhost:8000/products/{product_id}" \
  -H "Content-Type: application/json" \
  -d '{"price": 899.99}'
```

### Delete Product
```bash
curl -X DELETE "http://localhost:8000/products/{product_id}"
```

## Database Collections

The API works with any MongoDB collection. Common examples:
- `products` - Product catalog
- `users` - User accounts (for authentication)
- `orders` - Order management
- `customers` - Customer information

## Error Handling

The API provides comprehensive error handling:
- `400` - Bad Request (invalid ObjectId, missing credentials)
- `401` - Unauthorized (invalid login)
- `404` - Not Found (document doesn't exist)
- `500` - Internal Server Error (database connection issues)

## Security Notes

- Passwords are stored as-is (consider hashing in production)
- CORS is set to allow all origins (restrict in production)
- HttpOnly cookies for session management
- Secure flag should be enabled in production with HTTPS

## Support

For issues and questions, please check the GitHub repository or create an issue.
