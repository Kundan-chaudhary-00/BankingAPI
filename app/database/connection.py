from app.config.settings import settings
from pymongo import AsyncMongoClient

clint = AsyncMongoClient(settings.mongodb_url)
database = clint[settings.mongodb_database]

def get_database():
    return database
