import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("FILE_SECRET_KEY")
fernet = Fernet(key)

def encrypt(data):
    return fernet.encrypt(data)

def decrypt(data):
    return fernet.decrypt(data)
