# Struktur Project Aplikasi Parkir

## File Backend (Core)

```
project/
├── app.py                    # Backend utama (Flask routes & logic)
├── config.py                 # Konfigurasi database & secret key
├── database.py               # Database connection & query executor
├── models.py                 # Database models & CRUD functions
├── midtrans_config.py        # Konfigurasi Midtrans payment
├── midtrans_helper.py        # Helper functions Midtrans API
├── parkir.sql                # Database schema
├── requirements.txt          # Python dependencies
└── README.md                 # Dokumentasi utama
```

## Folder

```
├── templates/                # HTML templates
│   ├── login.html
│   ├── dashboard_admin.html
│   ├── dashboard_petugas.html
│   ├── dashboard_owner.html
│   ├── user.html
│   ├── tarif.html
│   ├── area.html
│   ├── kendaraan.html
│   ├── transaksi.html
│   ├── pembayaran.html
│   ├── struk.html
│   ├── history.html
│   ├── log.html
│   ├── rekap.html
│   ├── approval_qris.html
│   ├── midtrans_payment.html
│   └── midtrans_status.html
│
└── static/                   # Assets
    ├── css/
    │   └── style.css         # Main stylesheet
    ├── js/
    │   ├── script.js         # Main JavaScript
    │   ├── flash-alert.js    # Flash alert handler
    │   └── welcome-alert.js  # Welcome alert handler
    └── uploads/              # Upload folder (QRIS bukti bayar)
```

## Cara Install

1. Install Python 3.x
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Import database:
   ```
   mysql -u root -p < parkir.sql
   ```
4. Edit config.py (sesuaikan database credentials)
5. Run aplikasi:
   ```
   python app.py
   ```
6. Buka browser: http://localhost:5000

## Default Login

- Admin: admin / admin
- Petugas: petugas / petugas
- Owner: owner / owner

## Fitur Utama

1. Login & Authentication
2. Dashboard per Role
3. Kelola Petugas (Admin)
4. Kelola Tarif (Admin)
5. Kelola Area Parkir (Admin)
6. Kelola Kendaraan (Admin)
7. Transaksi Parkir (Petugas)
8. Pembayaran (Cash/QRIS/Midtrans)
9. Cetak Struk
10. History Transaksi (Admin)
11. Log Aktivitas dengan Filter (Admin)
12. Rekap Transaksi (Owner)
13. Approval QRIS (Petugas)
14. Welcome Alert
15. Flash Messages

## Tech Stack

- Backend: Python Flask
- Database: MySQL
- Frontend: HTML, CSS, JavaScript
- Payment: Midtrans
- Style: Custom CSS (Modern Design)

## Project Clean

✅ Semua file debug dihapus
✅ Semua file test dihapus
✅ Semua dokumentasi duplikat dihapus
✅ Semua komentar HTML dihapus
✅ Hanya file penting yang tersisa

Total: 9 file backend + 2 folder (templates & static)
