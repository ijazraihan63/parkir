"""
Modul Models - Fungsi dan Prosedur untuk setiap tabel
Input: Data dari form/request
Proses: CRUD operations ke database
Output: Data hasil query atau status operasi
"""

from database import execute_query
from datetime import datetime
import hashlib

# ==================== USER FUNCTIONS ====================

def hash_password(password):
    """Hash password menggunakan SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_login(username, password):
    """
    Fungsi Login
    Input: username (string), password (string)
    Proses: Cek username dan password di database (tanpa hash)
    Output: User data jika valid, None jika tidak
    """
    query = "SELECT * FROM tb_user WHERE username = %s AND password = %s LIMIT 1"
    result = execute_query(query, (username, password), fetch=True)
    return result[0] if result else None

def get_all_users():
    """Ambil semua user dengan info area"""
    query = """SELECT u.*, a.nama_area 
               FROM tb_user u
               LEFT JOIN tb_area_parkir a ON u.id_area = a.id_area"""
    return execute_query(query, fetch=True)

def get_user_by_id(id_user):
    """Ambil user berdasarkan ID"""
    query = "SELECT * FROM tb_user WHERE id_user = %s LIMIT 1"
    result = execute_query(query, (id_user,), fetch=True)
    return result[0] if result else None

def create_user(nama, username, password, role, id_area=None):
    """
    Prosedur Create User
    Input: nama, username, password, role, id_area (optional)
    Proses: Insert data user baru ke database (password plain text)
    Output: Jumlah row yang terpengaruh
    """
    query = "INSERT INTO tb_user (nama_lengkap, username, password, role, id_area) VALUES (%s, %s, %s, %s, %s)"
    return execute_query(query, (nama, username, password, role, id_area))

def update_user(id_user, nama, username, role, status_aktif, id_area=None):
    """Update user tanpa password"""
    query = "UPDATE tb_user SET nama_lengkap=%s, username=%s, role=%s, status_aktif=%s, id_area=%s WHERE id_user=%s"
    return execute_query(query, (nama, username, role, status_aktif, id_area, id_user))

def update_user_password(id_user, password):
    """Update password user (plain text)"""
    query = "UPDATE tb_user SET password=%s WHERE id_user=%s"
    return execute_query(query, (password, id_user))

def increment_login_count(id_user):
    """
    Increment jumlah login user
    Input: id_user
    Proses: Tambah 1 ke kolom status_aktif setiap login
    Output: Jumlah row yang terpengaruh
    """
    query = "UPDATE tb_user SET status_aktif = COALESCE(status_aktif, 0) + 1 WHERE id_user = %s"
    return execute_query(query, (id_user,))

def delete_user(id_user):
    """Delete user"""
    query = "DELETE FROM tb_user WHERE id_user=%s"
    return execute_query(query, (id_user,))

# ==================== TARIF FUNCTIONS ====================

def get_all_tarif():
    """Ambil semua tarif dengan info area"""
    query = """SELECT t.*, a.nama_area 
               FROM tb_tarif t
               LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
               ORDER BY a.nama_area, t.jenis_kendaraan"""
    return execute_query(query, fetch=True)

def get_tarif_by_jenis_area(jenis, id_area):
    """Ambil tarif berdasarkan jenis kendaraan dan area"""
    query = """SELECT * FROM tb_tarif 
               WHERE jenis_kendaraan = %s AND id_area = %s 
               LIMIT 1"""
    result = execute_query(query, (jenis, id_area), fetch=True)
    return result[0] if result else None

def create_tarif(jenis, tarif, id_area):
    """Create tarif baru dengan area"""
    query = "INSERT INTO tb_tarif (jenis_kendaraan, tarif_per_jam, id_area) VALUES (%s, %s, %s)"
    return execute_query(query, (jenis, tarif, id_area))

def update_tarif(id_tarif, jenis, tarif, id_area):
    """Update tarif dengan area"""
    query = "UPDATE tb_tarif SET jenis_kendaraan=%s, tarif_per_jam=%s, id_area=%s WHERE id_tarif=%s"
    return execute_query(query, (jenis, tarif, id_area, id_tarif))

def delete_tarif(id_tarif):
    """Delete tarif"""
    query = "DELETE FROM tb_tarif WHERE id_tarif=%s"
    return execute_query(query, (id_tarif,))

# ==================== AREA PARKIR FUNCTIONS ====================

def get_all_area():
    """Ambil semua area parkir"""
    query = "SELECT * FROM tb_area_parkir"
    return execute_query(query, fetch=True)

def get_area_by_id(id_area):
    """Ambil area berdasarkan ID"""
    query = "SELECT * FROM tb_area_parkir WHERE id_area = %s LIMIT 1"
    result = execute_query(query, (id_area,), fetch=True)
    return result[0] if result else None

def create_area(nama, kapasitas):
    """Create area parkir baru"""
    query = "INSERT INTO tb_area_parkir (nama_area, kapasitas, terisi) VALUES (%s, %s, 0)"
    return execute_query(query, (nama, kapasitas))

def update_area(id_area, nama, kapasitas):
    """Update area parkir"""
    query = "UPDATE tb_area_parkir SET nama_area=%s, kapasitas=%s WHERE id_area=%s"
    return execute_query(query, (nama, kapasitas, id_area))

def delete_area(id_area):
    """Delete area parkir"""
    query = "DELETE FROM tb_area_parkir WHERE id_area=%s"
    return execute_query(query, (id_area,))

def update_area_terisi(id_area, increment=True):
    """Update jumlah terisi di area parkir"""
    if increment:
        query = "UPDATE tb_area_parkir SET terisi = terisi + 1 WHERE id_area=%s"
    else:
        query = "UPDATE tb_area_parkir SET terisi = terisi - 1 WHERE id_area=%s AND terisi > 0"
    return execute_query(query, (id_area,))

# ==================== KENDARAAN FUNCTIONS ====================

def get_all_kendaraan():
    """Ambil semua kendaraan"""
    query = "SELECT k.*, u.nama_lengkap as nama_user FROM tb_kendaraan k LEFT JOIN tb_user u ON k.id_user = u.id_user"
    return execute_query(query, fetch=True)

def get_kendaraan_by_plat(plat):
    """Ambil kendaraan berdasarkan plat nomor"""
    query = "SELECT * FROM tb_kendaraan WHERE plat_nomor = %s LIMIT 1"
    result = execute_query(query, (plat,), fetch=True)
    return result[0] if result else None

def create_kendaraan(plat, jenis, warna, pemilik, id_user=None):
    """Create kendaraan baru (password plain text)"""
    query = "INSERT INTO tb_kendaraan (plat_nomor, jenis_kendaraan, warna, pemilik, id_user) VALUES (%s, %s, %s, %s, %s)"
    return execute_query(query, (plat, jenis, warna, pemilik, id_user))

def update_kendaraan(id_kendaraan, plat, jenis, warna, pemilik):
    """Update kendaraan"""
    query = "UPDATE tb_kendaraan SET plat_nomor=%s, jenis_kendaraan=%s, warna=%s, pemilik=%s WHERE id_kendaraan=%s"
    return execute_query(query, (plat, jenis, warna, pemilik, id_kendaraan))

def delete_kendaraan(id_kendaraan):
    """Delete kendaraan"""
    query = "DELETE FROM tb_kendaraan WHERE id_kendaraan=%s"
    return execute_query(query, (id_kendaraan,))

# ==================== TRANSAKSI FUNCTIONS ====================

def create_transaksi_masuk(id_kendaraan, id_tarif, id_user, id_area):
    """
    Prosedur Transaksi Masuk
    Input: id_kendaraan, id_tarif, id_user, id_area
    Proses: Insert transaksi baru dengan status masuk
    Output: ID transaksi yang baru dibuat
    """
    from database import get_db_connection
    
    waktu_masuk = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn = get_db_connection()
    if not conn:
        print("ERROR: Tidak bisa connect ke database")
        return None
    
    cursor = conn.cursor(dictionary=True)
    try:
        # Insert transaksi
        query = """INSERT INTO tb_transaksi (id_kendaraan, waktu_masuk, id_tarif, status, id_user, id_area) 
                   VALUES (%s, %s, %s, 'masuk', %s, %s)"""
        cursor.execute(query, (id_kendaraan, waktu_masuk, id_tarif, id_user, id_area))
        conn.commit()
        
        # Get last insert ID
        id_parkir = cursor.lastrowid
        print(f"DEBUG: Transaksi berhasil dibuat dengan ID: {id_parkir}")
        
        # Update area terisi
        cursor.execute("UPDATE tb_area_parkir SET terisi = terisi + 1 WHERE id_area = %s", (id_area,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return id_parkir
        
    except Exception as e:
        conn.rollback()
        print(f"ERROR create_transaksi_masuk: {e}")
        cursor.close()
        conn.close()
        return None

def get_transaksi_detail(id_parkir):
    """
    Fungsi untuk mendapatkan detail transaksi dengan perhitungan biaya
    Input: id_parkir
    Output: Data transaksi dengan biaya yang sudah dihitung
    """
    query_get = """SELECT t.*, tar.tarif_per_jam, t.id_area, k.plat_nomor, k.jenis_kendaraan, a.nama_area
                   FROM tb_transaksi t 
                   JOIN tb_tarif tar ON t.id_tarif = tar.id_tarif 
                   JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
                   LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
                   WHERE t.id_parkir = %s LIMIT 1"""
    transaksi = execute_query(query_get, (id_parkir,), fetch=True)
    
    if not transaksi:
        return None
    
    transaksi = transaksi[0]
    
    # Hitung durasi dan biaya
    waktu_keluar = datetime.now()
    waktu_masuk = transaksi['waktu_masuk']
    durasi_detik = (waktu_keluar - waktu_masuk).total_seconds()
    durasi_jam = int(durasi_detik / 3600) + (1 if durasi_detik % 3600 > 0 else 0)
    durasi_jam = max(1, durasi_jam)  # Minimal 1 jam
    
    biaya = durasi_jam * float(transaksi['tarif_per_jam'])
    
    transaksi['durasi_jam_hitung'] = durasi_jam
    transaksi['biaya_total_hitung'] = biaya
    transaksi['waktu_keluar_hitung'] = waktu_keluar.strftime('%Y-%m-%d %H:%M:%S')
    
    return transaksi

def update_transaksi_keluar(id_parkir, id_user, metode_bayar='cash', nominal_bayar=0, bukti_bayar=None):
    """
    Prosedur Transaksi Keluar dengan Pembayaran
    Input: id_parkir, id_user, metode_bayar, nominal_bayar, bukti_bayar
    Proses: Update waktu keluar, hitung durasi, biaya, dan kembalian
    Output: Data transaksi lengkap
    """
    waktu_keluar = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Ambil data transaksi
    transaksi = get_transaksi_detail(id_parkir)
    
    if not transaksi:
        return None
    
    durasi_jam = transaksi['durasi_jam_hitung']
    biaya = transaksi['biaya_total_hitung']
    
    # Hitung kembalian untuk cash
    kembalian = 0
    status_bayar = 'approved'  # Cash langsung approved
    
    if metode_bayar == 'cash':
        kembalian = float(nominal_bayar) - float(biaya)
    elif metode_bayar == 'qris':
        status_bayar = 'pending'  # QRIS perlu approval
    
    # Update transaksi
    query_update = """UPDATE tb_transaksi 
                      SET waktu_keluar=%s, durasi_jam=%s, biaya_total=%s, status='keluar',
                          metode_bayar=%s, nominal_bayar=%s, kembalian=%s, bukti_bayar=%s, status_bayar=%s
                      WHERE id_parkir=%s"""
    execute_query(query_update, (waktu_keluar, durasi_jam, biaya, metode_bayar, nominal_bayar, kembalian, bukti_bayar, status_bayar, id_parkir))
    
    # Update area terisi
    update_area_terisi(transaksi['id_area'], increment=False)
    
    # Return data lengkap
    query_final = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, tar.tarif_per_jam, a.nama_area
                     FROM tb_transaksi t
                     JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
                     JOIN tb_tarif tar ON t.id_tarif = tar.id_tarif
                     LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
                     WHERE t.id_parkir = %s LIMIT 1"""
    result = execute_query(query_final, (id_parkir,), fetch=True)
    return result[0] if result else None

def get_transaksi_aktif():
    """Ambil transaksi yang masih aktif (belum keluar)"""
    query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, a.nama_area
               FROM tb_transaksi t
               JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
               LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
               WHERE t.status = 'masuk'
               ORDER BY t.waktu_masuk DESC"""
    return execute_query(query, fetch=True)

def get_rekap_transaksi(tanggal_awal, tanggal_akhir, id_area=None):
    """
    Fungsi Rekap Transaksi
    Input: tanggal_awal, tanggal_akhir, id_area (optional)
    Proses: Query transaksi dalam rentang waktu, bisa filter per area
    Output: Array transaksi dan total pendapatan
    """
    if id_area:
        query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, u.nama_lengkap as petugas, a.nama_area
                   FROM tb_transaksi t
                   JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
                   LEFT JOIN tb_user u ON t.id_user = u.id_user
                   LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
                   WHERE t.status = 'keluar' 
                   AND DATE(t.waktu_keluar) BETWEEN %s AND %s
                   AND t.id_area = %s
                   ORDER BY t.waktu_keluar DESC"""
        transaksi = execute_query(query, (tanggal_awal, tanggal_akhir, id_area), fetch=True)
    else:
        query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, u.nama_lengkap as petugas, a.nama_area
                   FROM tb_transaksi t
                   JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
                   LEFT JOIN tb_user u ON t.id_user = u.id_user
                   LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
                   WHERE t.status = 'keluar' 
                   AND DATE(t.waktu_keluar) BETWEEN %s AND %s
                   ORDER BY t.waktu_keluar DESC"""
        transaksi = execute_query(query, (tanggal_awal, tanggal_akhir), fetch=True)
    
    # Hitung total
    total = sum([float(t['biaya_total']) for t in transaksi]) if transaksi else 0
    
    return {
        'transaksi': transaksi,
        'total': total,
        'jumlah': len(transaksi) if transaksi else 0
    }

def get_all_transaksi(limit=100):
    """
    Fungsi Get All History Transaksi (untuk admin)
    Input: limit (int)
    Proses: Query semua transaksi yang sudah keluar
    Output: Array transaksi
    """
    query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, k.pemilik, 
                      u.nama_lengkap as petugas, a.nama_area
               FROM tb_transaksi t
               JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
               LEFT JOIN tb_user u ON t.id_user = u.id_user
               LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
               WHERE t.status = 'keluar'
               ORDER BY t.waktu_keluar DESC
               LIMIT %s"""
    return execute_query(query, (limit,), fetch=True)

def get_transaksi_stats():
    """
    Fungsi Get Statistik Transaksi
    Output: Dict dengan statistik transaksi
    """
    # Total transaksi hari ini
    query_today = """SELECT COUNT(*) as total, COALESCE(SUM(biaya_total), 0) as pendapatan
                     FROM tb_transaksi 
                     WHERE DATE(waktu_keluar) = CURDATE() AND status = 'keluar'"""
    today = execute_query(query_today, fetch=True)
    
    # Total transaksi bulan ini
    query_month = """SELECT COUNT(*) as total, COALESCE(SUM(biaya_total), 0) as pendapatan
                     FROM tb_transaksi 
                     WHERE MONTH(waktu_keluar) = MONTH(CURDATE()) 
                     AND YEAR(waktu_keluar) = YEAR(CURDATE())
                     AND status = 'keluar'"""
    month = execute_query(query_month, fetch=True)
    
    # Kendaraan yang sedang parkir
    query_active = """SELECT COUNT(*) as total FROM tb_transaksi WHERE status = 'masuk'"""
    active = execute_query(query_active, fetch=True)
    
    return {
        'today': today[0] if today else {'total': 0, 'pendapatan': 0},
        'month': month[0] if month else {'total': 0, 'pendapatan': 0},
        'active': active[0]['total'] if active else 0
    }

def get_transaksi_pending_qris():
    """
    Fungsi Get Transaksi QRIS yang Pending Approval
    Output: Array transaksi QRIS pending
    """
    query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, k.pemilik, a.nama_area
               FROM tb_transaksi t
               JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
               LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
               WHERE t.metode_bayar = 'qris' AND t.status_bayar = 'pending'
               ORDER BY t.waktu_keluar DESC"""
    return execute_query(query, fetch=True)

def approve_reject_qris(id_parkir, status, id_user):
    """
    Fungsi Approve/Reject Pembayaran QRIS
    Input: id_parkir, status (approved/rejected), id_user
    Output: Status berhasil/gagal
    """
    query = "UPDATE tb_transaksi SET status_bayar = %s WHERE id_parkir = %s"
    result = execute_query(query, (status, id_parkir))
    
    if result:
        from database import execute_query as eq
        eq("INSERT INTO tb_log_aktivitas (id_user, aktivitas, waktu_aktivitas) VALUES (%s, %s, NOW())", 
           (id_user, f"{'Approve' if status == 'approved' else 'Reject'} QRIS Payment ID: {id_parkir}"))
    
    return result

# ==================== LOG AKTIVITAS FUNCTIONS ====================

def create_log(id_user, aktivitas):
    """
    Prosedur Create Log
    Input: id_user, aktivitas (string)
    Proses: Insert log aktivitas ke database
    Output: Status berhasil/gagal
    """
    waktu = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    query = "INSERT INTO tb_log_aktivitas (id_user, aktivitas, waktu_aktivitas) VALUES (%s, %s, %s)"
    return execute_query(query, (id_user, aktivitas, waktu))

def get_all_logs(limit=100):
    """
    Fungsi Get Logs
    Input: limit (int)
    Proses: Query log dengan limit untuk efisiensi
    Output: Array log aktivitas
    """
    query = """SELECT l.*, u.nama_lengkap, u.role 
               FROM tb_log_aktivitas l
               JOIN tb_user u ON l.id_user = u.id_user
               ORDER BY l.waktu_aktivitas DESC
               LIMIT %s"""
    return execute_query(query, (limit,), fetch=True)
