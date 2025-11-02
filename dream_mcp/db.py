from pymongo import MongoClient
from .config import MONGO_CONNECTION_URL, DATABASE, TABLE_DREAMS


mongo_client = MongoClient(MONGO_CONNECTION_URL)
database = mongo_client[DATABASE]
dreams_collection = database[TABLE_DREAMS]

