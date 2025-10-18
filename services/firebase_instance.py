import os
from google.cloud import firestore
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()

# Firestore sẽ tự động dùng GOOGLE_APPLICATION_CREDENTIALS
db = firestore.Client()

def get_firestore_client():
    return db
