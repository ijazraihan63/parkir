# 🅿️ APLIKASI PARKIR

Aplikasi manajemen parkir berbasis web dengan Python Flask dan MySQL.

## 📋 Fitur

### Admin
- ✅ Kelola User (CRUD)
- ✅ Kelola Tarif Parkir (CRUD)
- ✅ Kelola Area Parkir (CRUD)
- ✅ Kelola Kendaraan (CRUD)
- ✅ Akses Log Aktivitas

### Petugas
- ✅ Transaksi Kendaraan Masuk
- ✅ Transaksi Kendaraan Keluar
- ✅ Cetak Struk Parkir

### Owner
- ✅ Rekap Transaksi berdasarkan periode
- ✅ Laporan Pendapatan

## 🚀 Cara Instalasi

### 1. Persiapan
```bash
# Clone atau download project
# Pastikan Python 3.x dan MySQL sudah terinstall
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup Database
```bash
# Buat database
mysql -u root -p
CREATE DATABASE parkir;
exit;

# Import database
mysql -u root -p parkir < parkir.sql
```

### 4. Konfigurasi
Edit file `config.py` sesuai dengan konfigurasi MySQL Anda:
```python
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = 'your_password'
DB_NAME = 'parkir'
```

### 5. Jalankan Aplikasi
```bash
python app.py
```

Buka browser: `http://localhost:5000`

## 👤 Akun Demo

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Petugas | petugas | petugas123 |
| Owner | owner | owner123 |

## 📁 Struktur Proyek

```
aplikasi-parkir/
├── app.py                  # Main application
├── models.py               # Database models & functions
├── database.py             # Database connection
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── parkir.sql             # Database schema
├── DOKUMENTASI.md         # Dokumentasi lengkap
├── DOKUMENTASI_MODUL.md   # Dokumentasi fungsi/prosedur
├── LAPORAN_EVALUASI.md    # Laporan evaluasi
├── static/
│   ├── css/style.css
│   └── js/script.js
└── templates/
    └── *.html
```

## 🛠️ Teknologi

- **Backend**: Python 3.x, Flask
- **Database**: MySQL 8.0
- **Frontend**: HTML5, CSS3, JavaScript
- **Library**: mysql-connector-python

## 📖 Dokumentasi

Dokumentasi lengkap tersedia di:
- `DOKUMENTASI.md` - Analisis, desain, flowchart
- `DOKUMENTASI_MODUL.md` - Dokumentasi fungsi/prosedur
- `LAPORAN_EVALUASI.md` - Evaluasi dan rencana pengembangan

## 🔒 Keamanan

- Password di-hash dengan SHA256
- Session management
- Role-based access control
- SQL injection prevention

## 📝 Lisensi

Project ini dibuat untuk keperluan tugas kuliah.

## 👨‍💻 Developer

Novice Programmer - Software Developer Company

---

**Versi**: 1.0.0  
**Tanggal**: Februari 2026
