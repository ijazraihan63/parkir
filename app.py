"""
Aplikasi Parkir - Main Application
Backend menggunakan Flask Framework
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from config import Config
import models
from datetime import datetime
from midtrans_helper import create_transaction, check_transaction_status, generate_order_id
from midtrans_config import MIDTRANS_CLIENT_KEY

app = Flask(__name__)
app.config.from_object(Config)

# ==================== HELPER FUNCTIONS ====================

def login_required(role=None):
    """Decorator untuk cek login"""
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if role and session.get('role') not in role:
                return "Akses Ditolak", 403
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# ==================== ROUTES ====================

@app.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        return redirect(url_for(f'dashboard_{role}'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Route Login
    Input: username, password dari form
    Proses: Validasi login, create session, log aktivitas
    Output: Redirect ke dashboard sesuai role
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = models.verify_login(username, password)
        if user:
            session['user_id'] = user['id_user']
            session['username'] = user['username']
            session['nama'] = user['nama_lengkap']
            session['role'] = user['role']
            session['show_welcome'] = True  # Flag untuk menampilkan alert
            
            # Increment jumlah login
            models.increment_login_count(user['id_user'])
            
            models.create_log(user['id_user'], f"Login - {user['role']}")
            
            return redirect(url_for(f"dashboard_{user['role']}"))
        else:
            return render_template('login.html', error="Akun belum terdaftar atau password salah")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Route Logout"""
    if 'user_id' in session:
        models.create_log(session['user_id'], "Logout")
    session.clear()
    return redirect(url_for('login'))

@app.route('/clear-welcome-flag', methods=['POST'])
def clear_welcome_flag():
    """Clear welcome flag setelah ditampilkan"""
    if 'show_welcome' in session:
        session.pop('show_welcome')
    return '', 204

# ==================== DASHBOARD ROUTES ====================

@app.route('/dashboard/admin')
@login_required(role=['admin'])
def dashboard_admin():
    return render_template('dashboard_admin.html')

@app.route('/dashboard/petugas')
@login_required(role=['petugas'])
def dashboard_petugas():
    return render_template('dashboard_petugas.html')

@app.route('/dashboard/owner')
@login_required(role=['owner'])
def dashboard_owner():
    return render_template('dashboard_owner.html')

# ==================== USER CRUD (Admin Only) ====================

@app.route('/user')
@login_required(role=['admin'])
def user_list():
    users = models.get_all_users()
    areas = models.get_all_area()
    return render_template('user.html', users=users, areas=areas)

@app.route('/user/create', methods=['POST'])
@login_required(role=['admin'])
def user_create():
    nama = request.form.get('nama')
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    id_area = request.form.get('id_area')
    
    # Validasi: hanya bisa menambahkan petugas
    if role not in ['petugas']:
        flash('Error: Hanya bisa menambahkan user dengan role Petugas.', 'error')
        return redirect(url_for('user_list'))
    
    # Validasi: petugas harus punya area
    if role == 'petugas' and not id_area:
        flash('Error: Petugas harus memiliki area parkir.', 'error')
        return redirect(url_for('user_list'))
    
    # Convert empty string to None
    if id_area == '':
        id_area = None
    
    models.create_user(nama, username, password, role, id_area)
    models.create_log(session['user_id'], f"Create User: {username}")
    flash(f'Petugas {nama} berhasil ditambahkan!', 'success')
    return redirect(url_for('user_list'))

@app.route('/user/update/<int:id>', methods=['POST'])
@login_required(role=['admin'])
def user_update(id):
    nama = request.form.get('nama')
    username = request.form.get('username')
    role = request.form.get('role')
    status = request.form.get('status_aktif', 1)
    password = request.form.get('password')
    id_area = request.form.get('id_area')
    
    # Validasi: petugas harus punya area
    if role == 'petugas' and not id_area:
        flash('Error: Petugas harus memiliki area parkir.', 'error')
        return redirect(url_for('user_list'))
    
    # Convert empty string to None
    if id_area == '':
        id_area = None
    
    models.update_user(id, nama, username, role, status, id_area)
    if password:
        models.update_user_password(id, password)
    
    models.create_log(session['user_id'], f"Update User: {username}")
    flash(f'Data petugas {nama} berhasil diupdate!', 'success')
    return redirect(url_for('user_list'))

@app.route('/user/delete/<int:id>')
@login_required(role=['admin'])
def user_delete(id):
    # Cek role user yang akan dihapus
    user = models.get_user_by_id(id)
    
    if not user:
        flash('User tidak ditemukan.', 'error')
        return redirect(url_for('user_list'))
    
    # Validasi: hanya petugas yang bisa dihapus
    if user['role'] in ['admin', 'owner']:
        flash('Error: Admin dan Owner tidak dapat dihapus dari menu ini.', 'error')
        return redirect(url_for('user_list'))
    
    nama = user['nama_lengkap']
    models.delete_user(id)
    models.create_log(session['user_id'], f"Delete User ID: {id}")
    flash(f'Petugas {nama} berhasil dihapus!', 'success')
    return redirect(url_for('user_list'))

# ==================== TARIF CRUD (Admin Only) ====================

@app.route('/tarif')
@login_required(role=['admin'])
def tarif_list():
    tarif = models.get_all_tarif()
    areas = models.get_all_area()
    return render_template('tarif.html', tarif=tarif, areas=areas)

@app.route('/tarif/create', methods=['POST'])
@login_required(role=['admin'])
def tarif_create():
    jenis = request.form.get('jenis')
    tarif = request.form.get('tarif')
    id_area = request.form.get('id_area')
    
    models.create_tarif(jenis, tarif, id_area)
    models.create_log(session['user_id'], f"Create Tarif: {jenis} - Area {id_area}")
    flash(f'Tarif {jenis} berhasil ditambahkan!', 'success')
    return redirect(url_for('tarif_list'))

@app.route('/tarif/update/<int:id>', methods=['POST'])
@login_required(role=['admin'])
def tarif_update(id):
    jenis = request.form.get('jenis')
    tarif = request.form.get('tarif')
    id_area = request.form.get('id_area')
    
    models.update_tarif(id, jenis, tarif, id_area)
    models.create_log(session['user_id'], f"Update Tarif: {jenis} - Area {id_area}")
    flash(f'Tarif {jenis} berhasil diupdate!', 'success')
    return redirect(url_for('tarif_list'))

@app.route('/tarif/delete/<int:id>')
@login_required(role=['admin'])
def tarif_delete(id):
    models.delete_tarif(id)
    models.create_log(session['user_id'], f"Delete Tarif ID: {id}")
    flash('Tarif berhasil dihapus!', 'success')
    return redirect(url_for('tarif_list'))

# ==================== AREA PARKIR CRUD (Admin Only) ====================

@app.route('/area')
@login_required(role=['admin'])
def area_list():
    areas = models.get_all_area()
    return render_template('area.html', areas=areas)

@app.route('/area/create', methods=['POST'])
@login_required(role=['admin'])
def area_create():
    nama = request.form.get('nama')
    kapasitas = request.form.get('kapasitas')
    
    models.create_area(nama, kapasitas)
    models.create_log(session['user_id'], f"Create Area: {nama}")
    flash(f'Area parkir {nama} berhasil ditambahkan!', 'success')
    return redirect(url_for('area_list'))

@app.route('/area/update/<int:id>', methods=['POST'])
@login_required(role=['admin'])
def area_update(id):
    nama = request.form.get('nama')
    kapasitas = request.form.get('kapasitas')
    
    models.update_area(id, nama, kapasitas)
    models.create_log(session['user_id'], f"Update Area: {nama}")
    flash(f'Area parkir {nama} berhasil diupdate!', 'success')
    return redirect(url_for('area_list'))

@app.route('/area/delete/<int:id>')
@login_required(role=['admin'])
def area_delete(id):
    models.delete_area(id)
    models.create_log(session['user_id'], f"Delete Area ID: {id}")
    flash('Area parkir berhasil dihapus!', 'success')
    return redirect(url_for('area_list'))

# ==================== KENDARAAN CRUD (Admin Only) ====================

@app.route('/kendaraan')
@login_required(role=['admin'])
def kendaraan_list():
    kendaraan = models.get_all_kendaraan()
    areas = models.get_all_area()
    return render_template('kendaraan.html', kendaraan=kendaraan, areas=areas)

@app.route('/kendaraan/create', methods=['POST'])
@login_required(role=['admin'])
def kendaraan_create():
    plat = request.form.get('plat')
    jenis = request.form.get('jenis')
    warna = request.form.get('warna')
    pemilik = request.form.get('pemilik')
    
    models.create_kendaraan(plat, jenis, warna, pemilik)
    models.create_log(session['user_id'], f"Create Kendaraan: {plat}")
    flash(f'Kendaraan {plat} berhasil ditambahkan!', 'success')
    return redirect(url_for('kendaraan_list'))

@app.route('/kendaraan/update/<int:id>', methods=['POST'])
@login_required(role=['admin'])
def kendaraan_update(id):
    plat = request.form.get('plat')
    jenis = request.form.get('jenis')
    warna = request.form.get('warna')
    pemilik = request.form.get('pemilik')
    
    models.update_kendaraan(id, plat, jenis, warna, pemilik)
    models.create_log(session['user_id'], f"Update Kendaraan: {plat}")
    flash(f'Kendaraan {plat} berhasil diupdate!', 'success')
    return redirect(url_for('kendaraan_list'))

@app.route('/kendaraan/delete/<int:id>')
@login_required(role=['admin'])
def kendaraan_delete(id):
    models.delete_kendaraan(id)
    models.create_log(session['user_id'], f"Delete Kendaraan ID: {id}")
    flash('Kendaraan berhasil dihapus!', 'success')
    return redirect(url_for('kendaraan_list'))

@app.route('/kendaraan/masuk/<int:id>', methods=['POST'])
@login_required(role=['admin'])
def kendaraan_masuk_admin(id):
    """
    Route Kendaraan Masuk (Admin)
    Input: id_kendaraan, id_area
    Proses: Create transaksi masuk
    Output: Redirect ke kendaraan list dengan alert
    """
    id_area = request.form.get('id_area')
    
    if not id_area:
        flash('Error: Area parkir harus dipilih.', 'error')
        return redirect(url_for('kendaraan_list'))
    
    # Get kendaraan data
    from database import execute_query
    query = "SELECT * FROM tb_kendaraan WHERE id_kendaraan = %s LIMIT 1"
    result = execute_query(query, (id,), fetch=True)
    
    if not result:
        flash('Error: Kendaraan tidak ditemukan.', 'error')
        return redirect(url_for('kendaraan_list'))
    
    kendaraan = result[0]
    jenis = kendaraan['jenis_kendaraan']
    plat = kendaraan['plat_nomor']
    
    # Get tarif berdasarkan jenis dan area
    tarif = models.get_tarif_by_jenis_area(jenis, id_area)
    
    if not tarif:
        flash(f'Error: Tarif untuk {jenis} di area ini belum diset.', 'error')
        return redirect(url_for('kendaraan_list'))
    
    # Create transaksi masuk
    id_parkir = models.create_transaksi_masuk(
        id,
        tarif['id_tarif'],
        session['user_id'],
        id_area
    )
    
    if id_parkir:
        models.create_log(session['user_id'], f"Kendaraan Masuk (Admin): {plat} - Area {id_area}")
        flash(f'Kendaraan {plat} berhasil masuk parkir!', 'success')
    else:
        flash('Error: Gagal membuat transaksi.', 'error')
    
    return redirect(url_for('kendaraan_list'))

# ==================== LOG AKTIVITAS (Admin Only) ====================

@app.route('/log')
@login_required(role=['admin'])
def log_list():
    """
    Route Log Aktivitas dengan Filter
    Input: user_id, role, tanggal_awal, tanggal_akhir (optional dari query params)
    Output: Render template log dengan data terfilter
    """
    # Get filter parameters
    user_id = request.args.get('user_id', '')
    role = request.args.get('role', '')
    tanggal_awal = request.args.get('tanggal_awal', '')
    tanggal_akhir = request.args.get('tanggal_akhir', '')
    
    # Build query with filters
    query = """SELECT l.*, u.nama_lengkap, u.role 
               FROM tb_log_aktivitas l
               JOIN tb_user u ON l.id_user = u.id_user
               WHERE 1=1"""
    params = []
    
    # Filter by user
    if user_id:
        query += " AND l.id_user = %s"
        params.append(user_id)
    
    # Filter by role
    if role:
        query += " AND u.role = %s"
        params.append(role)
    
    # Filter by date range
    if tanggal_awal:
        query += " AND DATE(l.waktu_aktivitas) >= %s"
        params.append(tanggal_awal)
    
    if tanggal_akhir:
        query += " AND DATE(l.waktu_aktivitas) <= %s"
        params.append(tanggal_akhir)
    
    query += " ORDER BY l.waktu_aktivitas DESC LIMIT 500"
    
    from database import execute_query
    logs = execute_query(query, tuple(params), fetch=True)
    
    # Get all users for filter dropdown
    users = models.get_all_users()
    
    return render_template('log.html', 
                         logs=logs, 
                         users=users,
                         filter_user_id=user_id,
                         filter_role=role,
                         filter_tanggal_awal=tanggal_awal,
                         filter_tanggal_akhir=tanggal_akhir)

@app.route('/history')
@login_required(role=['admin'])
def history_transaksi():
    """
    Route History Transaksi (Admin)
    Output: Render template history dengan semua transaksi
    """
    transaksi = models.get_all_transaksi(limit=500)
    stats = models.get_transaksi_stats()
    return render_template('history.html', transaksi=transaksi, stats=stats)

@app.route('/approval-qris')
@login_required(role=['petugas'])
def approval_qris():
    """
    Route Approval QRIS (Petugas)
    Output: Render template approval dengan transaksi QRIS pending
    """
    transaksi_pending = models.get_transaksi_pending_qris()
    return render_template('approval_qris.html', transaksi=transaksi_pending)

@app.route('/approval-qris/<int:id>/<status>')
@login_required(role=['petugas'])
def process_approval_qris(id, status):
    """
    Route Process Approval QRIS
    Input: id_parkir, status (approved/rejected)
    Output: Redirect ke approval page
    """
    if status in ['approved', 'rejected']:
        models.approve_reject_qris(id, status, session['user_id'])
        models.create_log(session['user_id'], f"{'Approve' if status == 'approved' else 'Reject'} QRIS ID: {id}")
    
    return redirect(url_for('approval_qris'))

# ==================== TRANSAKSI (Petugas) ====================

@app.route('/transaksi')
@login_required(role=['petugas'])
def transaksi_list():
    # Ambil area petugas yang login
    user = models.get_user_by_id(session['user_id'])
    id_area_petugas = user.get('id_area') if user else None
    
    # Filter transaksi berdasarkan area petugas
    if id_area_petugas:
        from database import execute_query
        query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, k.warna, k.pemilik, a.nama_area
                   FROM tb_transaksi t
                   JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
                   LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
                   WHERE t.status = 'masuk' AND t.id_area = %s
                   ORDER BY t.waktu_masuk DESC"""
        transaksi = execute_query(query, (id_area_petugas,), fetch=True)
    else:
        transaksi = models.get_transaksi_aktif()
    
    tarif = models.get_all_tarif()
    kendaraan = models.get_all_kendaraan()
    
    return render_template('transaksi.html', 
                         transaksi=transaksi, 
                         tarif=tarif, 
                         kendaraan=kendaraan,
                         user_area=id_area_petugas)

@app.route('/api/kendaraan/<plat>')
@login_required(role=['petugas'])
def api_get_kendaraan(plat):
    """
    API untuk get data kendaraan berdasarkan plat
    Output: JSON data kendaraan
    """
    kendaraan = models.get_kendaraan_by_plat(plat)
    if kendaraan:
        return jsonify({
            'success': True,
            'data': {
                'plat_nomor': kendaraan['plat_nomor'],
                'jenis_kendaraan': kendaraan['jenis_kendaraan'],
                'warna': kendaraan['warna'],
                'pemilik': kendaraan['pemilik']
            }
        })
    return jsonify({'success': False})

@app.route('/transaksi/masuk', methods=['POST'])
@login_required(role=['petugas'])
def transaksi_masuk():
    """
    Route Transaksi Masuk
    Input: plat_nomor, jenis_kendaraan, warna, pemilik
    Proses: Cek/create kendaraan, create transaksi masuk dengan area dari user, langsung ke pembayaran
    Output: Redirect ke halaman pembayaran
    """
    plat = request.form.get('plat')
    jenis = request.form.get('jenis')
    warna = request.form.get('warna')
    pemilik = request.form.get('pemilik')
    
    # Ambil area dari user yang login
    user = models.get_user_by_id(session['user_id'])
    id_area = user.get('id_area') if user else None
    
    # DEBUG: Print data yang diterima
    print(f"\n{'='*60}")
    print(f"DEBUG TRANSAKSI MASUK:")
    print(f"  Plat: '{plat}'")
    print(f"  Jenis: '{jenis}'")
    print(f"  Warna: '{warna}'")
    print(f"  Pemilik: '{pemilik}'")
    print(f"  ID Area (dari user): '{id_area}'")
    
    # Validasi input
    if not plat or not jenis:
        return "Data tidak lengkap! Plat dan jenis harus diisi.", 400
    
    # Validasi area petugas
    if not id_area:
        return "Anda belum memiliki area parkir. Silakan hubungi admin untuk mengatur area Anda.", 400
    
    # Cek kendaraan sudah ada atau belum
    kendaraan = models.get_kendaraan_by_plat(plat)
    if not kendaraan:
        print(f"  Kendaraan baru, membuat data kendaraan...")
        models.create_kendaraan(plat, jenis, warna, pemilik, session['user_id'])
        kendaraan = models.get_kendaraan_by_plat(plat)
    
    print(f"  ID Kendaraan: {kendaraan['id_kendaraan']}")
    
    # Get tarif berdasarkan jenis DAN area
    print(f"  Mencari tarif untuk jenis='{jenis}', id_area='{id_area}'")
    tarif = models.get_tarif_by_jenis_area(jenis, id_area)
    print(f"  Hasil tarif: {tarif}")
    
    if not tarif:
        return f"Tarif untuk {jenis} di area Anda belum diset. Silakan hubungi admin.", 400
    
    # Create transaksi
    print(f"  Membuat transaksi...")
    id_parkir = models.create_transaksi_masuk(
        kendaraan['id_kendaraan'],
        tarif['id_tarif'],
        session['user_id'],
        id_area
    )
    
    print(f"  ID Parkir yang dibuat: {id_parkir}")
    print(f"{'='*60}\n")
    
    if not id_parkir:
        return "Gagal membuat transaksi. Silakan coba lagi.", 500
    
    models.create_log(session['user_id'], f"Transaksi Masuk: {plat} - Area {id_area}")
    
    # Langsung redirect ke halaman pembayaran
    return redirect(url_for('transaksi_keluar', id=id_parkir))

@app.route('/transaksi/keluar/<int:id>')
@login_required(role=['petugas'])
def transaksi_keluar(id):
    """
    Route Halaman Pembayaran
    Input: id_parkir
    Proses: Tampilkan detail transaksi dan form pembayaran
    Output: Render halaman pembayaran
    """
    print(f"DEBUG: Mencari transaksi dengan ID: {id}")
    transaksi = models.get_transaksi_detail(id)
    print(f"DEBUG: Hasil transaksi: {transaksi}")
    
    if transaksi:
        return render_template('pembayaran.html', transaksi=transaksi)
    return f"Transaksi dengan ID {id} tidak ditemukan", 404

@app.route('/transaksi/bayar/<int:id>', methods=['POST'])
@login_required(role=['petugas'])
def transaksi_bayar(id):
    """
    Route Proses Pembayaran
    Input: id_parkir, metode_bayar, nominal_bayar (untuk cash), bukti_bayar (untuk qris)
    Proses: Update transaksi dengan data pembayaran
    Output: Redirect ke cetak struk
    """
    metode_bayar = request.form.get('metode_bayar', 'cash')
    nominal_bayar = request.form.get('nominal_bayar', 0)
    
    # Handle upload bukti untuk QRIS
    bukti_bayar = None
    if metode_bayar == 'qris' and 'bukti_bayar' in request.files:
        file = request.files['bukti_bayar']
        if file and file.filename:
            import os
            from werkzeug.utils import secure_filename
            
            # Buat folder uploads jika belum ada
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            
            # Simpan file
            filename = secure_filename(f"{id}_{file.filename}")
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            bukti_bayar = f"uploads/{filename}"
    
    # Update transaksi
    transaksi = models.update_transaksi_keluar(id, session['user_id'], metode_bayar, nominal_bayar, bukti_bayar)
    
    if transaksi:
        models.create_log(session['user_id'], f"Transaksi Keluar: ID {id} - {metode_bayar}")
        return redirect(url_for('cetak_struk', id=id))
    return "Transaksi tidak ditemukan", 404

@app.route('/struk/<int:id>')
@login_required(role=['petugas'])
def cetak_struk(id):
    """
    Route Cetak Struk
    Input: id_parkir
    Proses: Ambil data transaksi lengkap
    Output: Render template struk
    """
    from database import execute_query
    query = """SELECT t.*, k.plat_nomor, k.jenis_kendaraan, k.warna, k.pemilik,
                      tar.tarif_per_jam, a.nama_area, u.nama_lengkap as petugas
               FROM tb_transaksi t
               JOIN tb_kendaraan k ON t.id_kendaraan = k.id_kendaraan
               JOIN tb_tarif tar ON t.id_tarif = tar.id_tarif
               LEFT JOIN tb_area_parkir a ON t.id_area = a.id_area
               LEFT JOIN tb_user u ON t.id_user = u.id_user
               WHERE t.id_parkir = %s LIMIT 1"""
    result = execute_query(query, (id,), fetch=True)
    
    if result:
        return render_template('struk.html', data=result[0])
    return "Struk tidak ditemukan", 404

# ==================== MIDTRANS PAYMENT ROUTES ====================

@app.route('/midtrans/create-payment/<int:id>', methods=['POST'])
@login_required(role=['petugas'])
def create_midtrans_payment(id):
    """
    Route Create Midtrans Payment
    Input: id_parkir
    Proses: Create Midtrans transaction dan get snap token
    Output: Render halaman pembayaran Midtrans
    """
    print(f"\n{'='*60}")
    print(f"CREATE MIDTRANS PAYMENT")
    print(f"ID Parkir: {id}")
    print(f"{'='*60}\n")
    
    transaksi = models.get_transaksi_detail(id)
    
    if not transaksi:
        print("ERROR: Transaksi tidak ditemukan")
        return "Transaksi tidak ditemukan", 404
    
    print(f"Transaksi ditemukan:")
    print(f"  Plat: {transaksi['plat_nomor']}")
    print(f"  Jenis: {transaksi['jenis_kendaraan']}")
    print(f"  Total: Rp {transaksi['biaya_total_hitung']}")
    
    # Generate order ID
    order_id = generate_order_id(id)
    print(f"Order ID: {order_id}")
    
    # Customer details
    customer_details = {
        'first_name': transaksi.get('pemilik', 'Customer'),
        'email': f"customer{id}@parkir.com",
        'phone': '08123456789'
    }
    
    # Item details
    item_details = [{
        'id': f'parkir-{id}',
        'price': int(transaksi['biaya_total_hitung']),
        'quantity': 1,
        'name': f"Parkir {transaksi['jenis_kendaraan']} - {transaksi['plat_nomor']}"
    }]
    
    print("Creating Midtrans transaction...")
    
    # Create transaction
    result = create_transaction(
        order_id=order_id,
        gross_amount=int(transaksi['biaya_total_hitung']),
        customer_details=customer_details,
        item_details=item_details
    )
    
    if result['success']:
        print("✓ Midtrans transaction created successfully")
        print(f"  Token: {result['token'][:20]}...")
        print(f"  Redirect URL: {result['redirect_url']}")
        
        # Save Midtrans data to database
        from database import execute_query
        query = """UPDATE tb_transaksi 
                   SET midtrans_order_id = %s, 
                       midtrans_token = %s, 
                       midtrans_redirect_url = %s,
                       midtrans_transaction_status = 'pending',
                       metode_bayar = 'midtrans'
                   WHERE id_parkir = %s"""
        execute_query(query, (order_id, result['token'], result['redirect_url'], id))
        
        print("✓ Data saved to database")
        print(f"{'='*60}\n")
        
        # Render payment page with snap token
        return render_template('midtrans_payment.html', 
                             transaksi=transaksi,
                             snap_token=result['token'],
                             order_id=order_id,
                             client_key=MIDTRANS_CLIENT_KEY)
    else:
        print(f"✗ Error creating Midtrans transaction: {result.get('error')}")
        print(f"{'='*60}\n")
        return f"Error creating payment: {result.get('error', 'Unknown error')}", 500

@app.route('/midtrans/callback')
def midtrans_callback():
    """
    Route Midtrans Callback
    Input: order_id, status dari query params
    Proses: Update status transaksi berdasarkan callback
    Output: Redirect ke struk atau halaman status
    """
    order_id = request.args.get('order_id')
    status = request.args.get('status')
    
    print(f"\n{'='*60}")
    print(f"MIDTRANS CALLBACK")
    print(f"Order ID: {order_id}")
    print(f"Status: {status}")
    print(f"{'='*60}\n")
    
    if not order_id:
        return "Order ID tidak ditemukan", 400
    
    # Get transaction from database
    from database import execute_query
    query = "SELECT id_parkir FROM tb_transaksi WHERE midtrans_order_id = %s LIMIT 1"
    result = execute_query(query, (order_id,), fetch=True)
    
    if not result:
        print(f"ERROR: Transaksi dengan order_id {order_id} tidak ditemukan di database")
        return "Transaksi tidak ditemukan", 404
    
    id_parkir = result[0]['id_parkir']
    print(f"Found transaction ID: {id_parkir}")
    
    # Check status from Midtrans
    status_result = check_transaction_status(order_id)
    
    if status_result['success']:
        midtrans_status = status_result['status']
        transaction_status = midtrans_status.get('transaction_status', 'pending')
        
        print(f"Midtrans Status: {transaction_status}")
        
        # Update database
        if transaction_status in ['capture', 'settlement']:
            # Payment success - Complete the transaction
            print("Payment SUCCESS - Completing transaction...")
            
            # Get transaction details first
            transaksi = models.get_transaksi_detail(id_parkir)
            
            if transaksi:
                waktu_keluar = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                durasi_jam = transaksi['durasi_jam_hitung']
                biaya = transaksi['biaya_total_hitung']
                
                query_update = """UPDATE tb_transaksi 
                                SET midtrans_transaction_status = %s,
                                    status_bayar = 'approved',
                                    status = 'keluar',
                                    waktu_keluar = %s,
                                    durasi_jam = %s,
                                    biaya_total = %s,
                                    nominal_bayar = %s
                                WHERE midtrans_order_id = %s"""
                execute_query(query_update, (transaction_status, waktu_keluar, durasi_jam, biaya, biaya, order_id))
                
                # Update area terisi
                models.update_area_terisi(transaksi['id_area'], increment=False)
                
                models.create_log(session['user_id'], f"Midtrans Payment Success: {order_id}")
                
                print("Transaction completed successfully!")
                
                # Redirect to struk
                return redirect(url_for('cetak_struk', id=id_parkir))
            else:
                print("ERROR: Could not get transaction details")
                return "Error getting transaction details", 500
            
        elif transaction_status == 'pending':
            # Payment pending
            print("Payment PENDING")
            query_update = """UPDATE tb_transaksi 
                            SET midtrans_transaction_status = %s
                            WHERE midtrans_order_id = %s"""
            execute_query(query_update, (transaction_status, order_id))
            
            return render_template('midtrans_status.html', 
                                 status='pending',
                                 message='Pembayaran sedang diproses. Silakan selesaikan pembayaran Anda.',
                                 id_parkir=id_parkir)
        else:
            # Payment failed/expired
            print(f"Payment FAILED/CANCELLED: {transaction_status}")
            query_update = """UPDATE tb_transaksi 
                            SET midtrans_transaction_status = %s
                            WHERE midtrans_order_id = %s"""
            execute_query(query_update, (transaction_status, order_id))
            
            return render_template('midtrans_status.html',
                                 status='failed',
                                 message='Pembayaran gagal atau dibatalkan.',
                                 id_parkir=id_parkir)
    else:
        print(f"ERROR checking status: {status_result.get('error')}")
    
    return "Error checking status", 500

@app.route('/midtrans/notification', methods=['POST'])
def midtrans_notification():
    """
    Route Midtrans Notification (Webhook)
    Input: JSON notification dari Midtrans
    Proses: Update status transaksi
    Output: JSON response
    """
    notification = request.get_json()
    
    order_id = notification.get('order_id')
    transaction_status = notification.get('transaction_status')
    fraud_status = notification.get('fraud_status')
    
    print(f"Midtrans Notification: {order_id} - {transaction_status}")
    
    # Update database based on notification
    from database import execute_query
    
    if transaction_status in ['capture', 'settlement']:
        if fraud_status == 'accept' or transaction_status == 'settlement':
            query = """UPDATE tb_transaksi 
                      SET midtrans_transaction_status = %s,
                          status_bayar = 'approved'
                      WHERE midtrans_order_id = %s"""
            execute_query(query, (transaction_status, order_id))
    elif transaction_status in ['cancel', 'deny', 'expire']:
        query = """UPDATE tb_transaksi 
                  SET midtrans_transaction_status = %s,
                      status_bayar = 'rejected'
                  WHERE midtrans_order_id = %s"""
        execute_query(query, (transaction_status, order_id))
    elif transaction_status == 'pending':
        query = """UPDATE tb_transaksi 
                  SET midtrans_transaction_status = %s
                  WHERE midtrans_order_id = %s"""
        execute_query(query, (transaction_status, order_id))
    
    return jsonify({'status': 'success'}), 200

# ==================== REKAP TRANSAKSI (Owner) ====================

@app.route('/rekap', methods=['GET', 'POST'])
@login_required(role=['owner'])
def rekap_transaksi():
    """
    Route Rekap Transaksi
    Input: tanggal_awal, tanggal_akhir, id_area (optional)
    Proses: Query transaksi dalam rentang waktu, bisa filter per area
    Output: Render template rekap dengan data
    """
    if request.method == 'POST':
        tanggal_awal = request.form.get('tanggal_awal')
        tanggal_akhir = request.form.get('tanggal_akhir')
        id_area = request.form.get('id_area')
    else:
        # Default hari ini
        tanggal_awal = datetime.now().strftime('%Y-%m-%d')
        tanggal_akhir = datetime.now().strftime('%Y-%m-%d')
        id_area = None
    
    # Convert empty string to None
    if id_area == '':
        id_area = None
    
    rekap = models.get_rekap_transaksi(tanggal_awal, tanggal_akhir, id_area)
    areas = models.get_all_area()
    models.create_log(session['user_id'], f"Akses Rekap: {tanggal_awal} - {tanggal_akhir}" + (f" Area {id_area}" if id_area else " All Area"))
    
    return render_template('rekap.html', 
                         rekap=rekap, 
                         areas=areas,
                         tanggal_awal=tanggal_awal, 
                         tanggal_akhir=tanggal_akhir,
                         id_area_selected=id_area)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
