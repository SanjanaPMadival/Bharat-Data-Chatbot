import os
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load .env from project root (one level up from backend folder)
root_dir = Path(__file__).resolve().parent.parent
load_dotenv(root_dir / '.env')

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv('MONGO_DB_NAME', 'bharat_data_connect')

# Create a motor client
client = AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]
users_collection = db['users']
queries_collection = db['queries']

async def connect_to_mongodb():
    """Initialize MongoDB connection"""
    try:
        # Test the connection
        await client.admin.command('ping')
        print(f"Successfully connected to MongoDB at {MONGO_URI}")
        print(f"Connected to database: {DB_NAME}")
        
        # Create indexes for better query performance
        await users_collection.create_index("email", unique=True)
        await queries_collection.create_index("email")
        
        return True
    except Exception as e:
        print(f"Failed to connect to MongoDB: {str(e)}")
        raise
