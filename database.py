"""
Modul Database Connection
Input: Konfigurasi database dari config.py
Proses: Membuat koneksi ke MySQL database
Output: Objek koneksi database
"""

import mysql.connector
from config import Config

def get_db_connection():
    """
    Fungsi untuk mendapatkan koneksi database
    Input: -
    Proses: Membuat koneksi ke MySQL menggunakan konfigurasi
    Output: Connection object atau None jika gagal
    """
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

def execute_query(query, params=None, fetch=False):
    """
    Fungsi untuk eksekusi query dengan efisien
    Input: query (string), params (tuple), fetch (boolean)
    Proses: Eksekusi query dan commit jika perlu
    Output: Result jika fetch=True, affected rows jika fetch=False
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.rowcount
    except Exception as e:
        conn.rollback()
        print(f"Query Error: {e}")
        return None
    finally:
        cursor.close()
        conn.close()
