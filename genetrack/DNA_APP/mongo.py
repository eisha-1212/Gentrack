# DNA_APP/mongo.py
from pymongo import MongoClient

try:
    # Connect to local MongoDB
    client = MongoClient("mongodb://localhost:27017/genetrackdb", serverSelectionTimeoutMS=5000)
    db = client["genetrackdb"]
    print("✅ Local MongoDB connected successfully")

except Exception as e:
    print("❌ Local MongoDB connection failed:", e)