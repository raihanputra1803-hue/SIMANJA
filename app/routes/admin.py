from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
from app import db
from app.models import User, Karyawan, Absensi, DailyActivity
from app.utils.decorators import admin_required
from datetime import datetime, date, timedelta
import pandas as pd
from io import BytesIO

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Dashboard admin"""
    total_karyawan = Karyawan.query.filter_by(status='aktif').count()
    total_hadir_hari_ini = Absensi.query.filter_by(tanggal=date.today()).count()
    total_aktivitas_hari_ini = DailyActivity.query.filter_by(tanggal=date.today()).count()
    
    # Absensi terbaru
    absensi_terbaru = Absensi.query.order_by(Absensi.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_karyawan=total_karyawan,
                         total_hadir=total_hadir_hari_ini,
                         total_aktivitas=total_aktivitas_hari_ini,
                         absensi_terbaru=absensi_terbaru)


# ==================== CRUD KARYAWAN ====================

@admin_bp.route('/karyawan')
@login_required
@admin_required
def karyawan_list():
    """Daftar semua karyawan"""
    karyawan = Karyawan.query.all()
    return render_template('admin/karyawan_list.html', karyawan=karyawan)


@admin_bp.route('/karyawan/tambah', methods=['GET', 'POST'])
@login_required
@admin_required
def karyawan_tambah():
    """Tambah karyawan baru"""
    if request.method == 'POST':
        # Buat user baru
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        nama = request.form.get('nama')
        role = request.form.get('role', 'karyawan')
        
        # Cek username/email sudah ada
        if User.query.filter_by(username=username).first():
            flash('Username sudah digunakan.', 'danger')
            return redirect(url_for('admin.karyawan_tambah'))
        
        if User.query.filter_by(email=email).first():
            flash('Email sudah digunakan.', 'danger')
            return redirect(url_for('admin.karyawan_tambah'))
        
        # Buat user
        user = User(
            username=username,
            email=email,
            nama_lengkap=nama,
            role=role
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # Get user.id
        
        # Buat karyawan
        karyawan = Karyawan(
            user_id=user.id,
            nip=request.form.get('nip'),
            nama=nama,
            email=email,
            telepon=request.form.get('telepon'),
            jabatan=request.form.get('jabatan'),
            departemen=request.form.get('departemen'),
            tanggal_bergabung=datetime.strptime(request.form.get('tanggal_bergabung'), '%Y-%m-%d').date() if request.form.get('tanggal_bergabung') else None,
            alamat=request.form.get('alamat')
        )
        db.session.add(karyawan)
        db.session.commit()
        
        flash(f'Karyawan {nama} berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.karyawan_list'))
    
    return render_template('admin/karyawan_form.html', karyawan=None, mode='tambah')


@admin_bp.route('/karyawan/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def karyawan_edit(id):
    """Edit data karyawan"""
    karyawan = Karyawan.query.get_or_404(id)
    
    if request.method == 'POST':
        karyawan.nama = request.form.get('nama')
        karyawan.email = request.form.get('email')
        karyawan.telepon = request.form.get('telepon')
        karyawan.jabatan = request.form.get('jabatan')
        karyawan.departemen = request.form.get('departemen')
        karyawan.alamat = request.form.get('alamat')
        karyawan.status = request.form.get('status', 'aktif')
        
        if request.form.get('tanggal_bergabung'):
            karyawan.tanggal_bergabung = datetime.strptime(
                request.form.get('tanggal_bergabung'), '%Y-%m-%d'
            ).date()
        
        # Update user role
        karyawan.user.role = request.form.get('role', 'karyawan')
        karyawan.user.nama_lengkap = karyawan.nama
        karyawan.user.email = karyawan.email
        
        db.session.commit()
        flash(f'Data karyawan {karyawan.nama} berhasil diperbarui.', 'success')
        return redirect(url_for('admin.karyawan_list'))
    
    return render_template('admin/karyawan_form.html', karyawan=karyawan, mode='edit')


@admin_bp.route('/karyawan/hapus/<int:id>', methods=['POST'])
@login_required
@admin_required
def karyawan_hapus(id):
    """Hapus karyawan"""
    karyawan = Karyawan.query.get_or_404(id)
    nama = karyawan.nama
    user = karyawan.user
    
    db.session.delete(karyawan)
    db.session.delete(user)
    db.session.commit()
    
    flash(f'Karyawan {nama} berhasil dihapus.', 'success')
    return redirect(url_for('admin.karyawan_list'))


@admin_bp.route('/karyawan/detail/<int:id>')
@login_required
@admin_required
def karyawan_detail(id):
    """Detail karyawan"""
    karyawan = Karyawan.query.get_or_404(id)
    absensi = karyawan.absensi.order_by(Absensi.tanggal.desc()).limit(10).all()
    activities = karyawan.daily_activities.order_by(DailyActivity.tanggal.desc()).limit(10).all()
    
    return render_template('admin/karyawan_detail.html', 
                         karyawan=karyawan, 
                         absensi=absensi,
                         activities=activities)


# ==================== LAPORAN ====================

@admin_bp.route('/laporan/absensi')
@login_required
@admin_required
def laporan_absensi():
    """Laporan absensi"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    karyawan_id = request.args.get('karyawan_id')
    
    query = Absensi.query
    
    if start_date:
        query = query.filter(Absensi.tanggal >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Absensi.tanggal <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if karyawan_id:
        query = query.filter(Absensi.karyawan_id == karyawan_id)
    
    absensi = query.order_by(Absensi.tanggal.desc()).all()
    karyawan_list = Karyawan.query.filter_by(status='aktif').all()
    
    return render_template('admin/laporan_absensi.html', 
                         absensi=absensi, 
                         karyawan_list=karyawan_list,
                         start_date=start_date,
                         end_date=end_date,
                         selected_karyawan=karyawan_id)


@admin_bp.route('/laporan/aktivitas')
@login_required
@admin_required
def laporan_aktivitas():
    """Laporan aktivitas kerja"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    karyawan_id = request.args.get('karyawan_id')
    
    query = DailyActivity.query
    
    if start_date:
        query = query.filter(DailyActivity.tanggal >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(DailyActivity.tanggal <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if karyawan_id:
        query = query.filter(DailyActivity.karyawan_id == karyawan_id)
    
    activities = query.order_by(DailyActivity.tanggal.desc(), DailyActivity.waktu_mulai.desc()).all()
    karyawan_list = Karyawan.query.filter_by(status='aktif').all()
    
    return render_template('admin/laporan_aktivitas.html', 
                         activities=activities, 
                         karyawan_list=karyawan_list,
                         start_date=start_date,
                         end_date=end_date,
                         selected_karyawan=karyawan_id)


@admin_bp.route('/laporan/export/absensi')
@login_required
@admin_required
def export_absensi():
    """Export laporan absensi ke Excel"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    karyawan_id = request.args.get('karyawan_id')
    
    query = Absensi.query
    
    if start_date:
        query = query.filter(Absensi.tanggal >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Absensi.tanggal <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if karyawan_id:
        query = query.filter(Absensi.karyawan_id == karyawan_id)
    
    absensi_list = query.order_by(Absensi.tanggal.desc()).all()
    
    # Prepare data for Excel
    data = []
    for a in absensi_list:
        data.append({
            'Tanggal': a.tanggal.strftime('%Y-%m-%d'),
            'Nama Karyawan': a.karyawan.nama,
            'NIP': a.karyawan.nip,
            'Jam Masuk': a.jam_masuk.strftime('%H:%M') if a.jam_masuk else '-',
            'Jam Pulang': a.jam_pulang.strftime('%H:%M') if a.jam_pulang else '-',
            'Tipe Kehadiran': a.tipe_kehadiran,
            'Lokasi Masuk': a.lokasi_masuk or '-',
            'Status': a.status,
            'Durasi (Jam)': a.get_durasi_kerja() or '-'
        })
    
    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Laporan Absensi')
    output.seek(0)
    
    filename = f'laporan_absensi_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    return Response(
        output.getvalue(),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


@admin_bp.route('/laporan/export/aktivitas')
@login_required
@admin_required
def export_aktivitas():
    """Export laporan aktivitas ke Excel"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    karyawan_id = request.args.get('karyawan_id')
    
    query = DailyActivity.query
    
    if start_date:
        query = query.filter(DailyActivity.tanggal >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(DailyActivity.tanggal <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if karyawan_id:
        query = query.filter(DailyActivity.karyawan_id == karyawan_id)
    
    activities = query.order_by(DailyActivity.tanggal.desc()).all()
    
    data = []
    for a in activities:
        data.append({
            'Tanggal': a.tanggal.strftime('%Y-%m-%d'),
            'Nama Karyawan': a.karyawan.nama,
            'NIP': a.karyawan.nip,
            'Waktu Mulai': a.waktu_mulai.strftime('%H:%M') if a.waktu_mulai else '-',
            'Waktu Selesai': a.waktu_selesai.strftime('%H:%M') if a.waktu_selesai else '-',
            'Judul': a.judul,
            'Deskripsi': a.deskripsi or '-',
            'Kategori': a.kategori or '-',
            'Status': a.status,
            'Prioritas': a.prioritas,
            'Durasi (Menit)': a.get_durasi() or '-'
        })
    
    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Laporan Aktivitas')
    output.seek(0)
    
    filename = f'laporan_aktivitas_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    return Response(
        output.getvalue(),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )
