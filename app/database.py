from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

def save_case(case_json):
    res = db.cases.insert_one(case_json)
    return str(res.inserted_id)

def save_chunk_metadata(case_id, chunk_meta):
    # chunk_meta contains chunk_id, case_title, section, text preview, etc
    db.chunks.insert_one({**chunk_meta, "case_id": case_id})

def load_all_chunks_from_mongo():
    collection = db["chunks"]
    return list(collection.find({}, {"_id": False}))