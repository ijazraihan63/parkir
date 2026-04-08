"""
Konfigurasi Aplikasi Parkir
Input: -
Proses: Menyimpan konfigurasi database dan aplikasi
Output: Variabel konfigurasi
"""

class Config:
    # Database Configuration
    DB_HOST = 'localhost'
    DB_USER = 'root'
    DB_PASSWORD = ''
    DB_NAME = 'parkir'
    
    # Flask Configuration
    SECRET_KEY = 'parkir-secret-key-2026'
    SESSION_TYPE = 'filesystem'
