from fastapi import FastAPI, HTTPException, Response, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pymongo import MongoClient
from bson import ObjectId
from typing import Dict, Any, Optional
import json
import os
import uvicorn

# MongoDB connection
MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"

# Initialize FastAPI app
app = FastAPI(title="FastAPI MongoDB API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add HTTP middleware for CORS headers
@app.middleware("http")
async def add_cors_headers(request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

# MongoDB client
try:
    client = MongoClient(MONGODB_URI)
    db = client[MONGODB_DB]
    print("Connected to MongoDB successfully!")
except Exception as e:
    print(f"Failed to connect to MongoDB: {e}")
    client = None
    db = None

def serialize_doc(doc):
    """Convert MongoDB document ObjectId to string"""
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

def parse_query_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """Parse and convert query parameters to appropriate types"""
    filters = {}
    for key, value in params.items():
        if key == "_id":
            # Don't convert _id to ObjectId for filtering
            filters[key] = value
        elif value.lower() == "true":
            filters[key] = True
        elif value.lower() == "false":
            filters[key] = False
        elif value.isdigit():
            filters[key] = int(value)
        elif value.replace(".", "").replace("-", "").isdigit() and value.count(".") == 1:
            filters[key] = float(value)
        else:
            filters[key] = value
    return filters

@app.get("/{entity}")
async def get_all(entity: str):
    """GET_ALL - Fetch all documents in the specified entity/collection"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        collection = db[entity]
        documents = list(collection.find())
        return [serialize_doc(doc) for doc in documents]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching documents: {str(e)}")

@app.get("/{entity}/id/{item_id}")
async def get_by_id(entity: str, item_id: str):
    """GET_BY_ID - Fetch a single document by MongoDB ObjectId"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        if not ObjectId.is_valid(item_id):
            raise HTTPException(status_code=400, detail="Invalid ObjectId format")
        
        collection = db[entity]
        document = collection.find_one({"_id": ObjectId(item_id)})
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return serialize_doc(document)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching document: {str(e)}")

@app.post("/{entity}")
async def save_new(entity: str, document: Dict[str, Any]):
    """SAVE_NEW - Save a new JSON object exactly as received"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        collection = db[entity]
        result = collection.insert_one(document)
        document["_id"] = str(result.inserted_id)
        return serialize_doc(document)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving document: {str(e)}")

@app.put("/{entity}/{item_id}")
async def update(entity: str, item_id: str, update_data: Dict[str, Any]):
    """UPDATE - Update an existing document by ObjectId with provided JSON fields"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        if not ObjectId.is_valid(item_id):
            raise HTTPException(status_code=400, detail="Invalid ObjectId format")
        
        collection = db[entity]
        result = collection.update_one(
            {"_id": ObjectId(item_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Return the updated document
        updated_doc = collection.find_one({"_id": ObjectId(item_id)})
        return serialize_doc(updated_doc)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating document: {str(e)}")

@app.get("/{entity}/filter")
async def get_filtered(entity: str, response: Response, **query_params):
    """GET_FILTERED - Fetch documents filtered dynamically by query parameters"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        filters = parse_query_params(query_params)
        collection = db[entity]
        documents = list(collection.find(filters))
        return [serialize_doc(doc) for doc in documents]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error filtering documents: {str(e)}")

@app.delete("/{entity}/{item_id}")
async def delete_by_id(entity: str, item_id: str):
    """DELETE_BY_ID - Delete a document by ObjectId"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        if not ObjectId.is_valid(item_id):
            raise HTTPException(status_code=400, detail="Invalid ObjectId format")
        
        collection = db[entity]
        result = collection.delete_one({"_id": ObjectId(item_id)})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {"message": "Document deleted successfully", "deleted_id": item_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

@app.post("/auth/login")
async def auth_login(credentials: Dict[str, str], response: Response):
    """AUTH_LOGIN - Authenticate against the users collection by username & password"""
    if not db:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        username = credentials.get("username")
        password = credentials.get("password")
        
        if not username or not password:
            raise HTTPException(status_code=400, detail="Username and password are required")
        
        collection = db["users"]
        user = collection.find_one({"username": username, "password": password})
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Set HttpOnly cookie
        user_id = str(user["_id"])
        response.set_cookie(
            key="session_user",
            value=user_id,
            httponly=True,
            secure=False,  # Set to True in production with HTTPS
            samesite="lax"
        )
        
        return {
            "message": "Login successful",
            "user": serialize_doc(user)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during authentication: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "FastAPI MongoDB API",
        "version": "1.0.0",
        "endpoints": {
            "GET_ALL": "/{entity}",
            "GET_BY_ID": "/{entity}/id/{item_id}",
            "SAVE_NEW": "/{entity}",
            "UPDATE": "/{entity}/{item_id}",
            "GET_FILTERED": "/{entity}/filter",
            "DELETE_BY_ID": "/{entity}/{item_id}",
            "AUTH_LOGIN": "/auth/login"
        }
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
