from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Karyawan, Absensi, DailyActivity
from datetime import datetime, date, time, timedelta

karyawan_bp = Blueprint('karyawan', __name__)


@karyawan_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard karyawan"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    if not karyawan:
        flash('Data karyawan tidak ditemukan. Hubungi administrator.', 'danger')
        return redirect(url_for('auth.logout'))
    
    # Cek absensi hari ini
    absensi_hari_ini = Absensi.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).first()
    
    # Aktivitas hari ini
    aktivitas_hari_ini = DailyActivity.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).order_by(DailyActivity.waktu_mulai.desc()).all()
    
    # Statistik bulan ini
    first_day = date.today().replace(day=1)
    total_hadir = Absensi.query.filter(
        Absensi.karyawan_id == karyawan.id,
        Absensi.tanggal >= first_day
    ).count()
    
    return render_template('karyawan/dashboard.html',
                         karyawan=karyawan,
                         absensi_hari_ini=absensi_hari_ini,
                         aktivitas_hari_ini=aktivitas_hari_ini,
                         total_hadir_bulan=total_hadir)


# ==================== ABSENSI ====================

@karyawan_bp.route('/absensi')
@login_required
def absensi():
    """Halaman absensi"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    absensi_hari_ini = Absensi.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).first()
    
    # Riwayat absensi 7 hari terakhir
    riwayat = Absensi.query.filter(
        Absensi.karyawan_id == karyawan.id,
        Absensi.tanggal >= date.today() - timedelta(days=7)
    ).order_by(Absensi.tanggal.desc()).all()
    
    return render_template('karyawan/absensi.html',
                         karyawan=karyawan,
                         absensi_hari_ini=absensi_hari_ini,
                         riwayat=riwayat)


@karyawan_bp.route('/absensi/masuk', methods=['POST'])
@login_required
def absensi_masuk():
    """Submit absensi masuk"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    # Cek sudah absen hari ini
    existing = Absensi.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).first()
    
    if existing:
        flash('Anda sudah melakukan absensi masuk hari ini.', 'warning')
        return redirect(url_for('karyawan.absensi'))
    
    tipe = request.form.get('tipe_kehadiran')
    lokasi = request.form.get('lokasi')
    latitude = request.form.get('latitude')
    longitude = request.form.get('longitude')
    
    absensi = Absensi(
        karyawan_id=karyawan.id,
        tanggal=date.today(),
        jam_masuk=datetime.now().time(),
        tipe_kehadiran=tipe,
        lokasi_masuk=lokasi,
        latitude_masuk=float(latitude) if latitude else None,
        longitude_masuk=float(longitude) if longitude else None,
        status='hadir'
    )
    db.session.add(absensi)
    db.session.commit()
    
    flash('Absensi masuk berhasil dicatat!', 'success')
    return redirect(url_for('karyawan.absensi'))


@karyawan_bp.route('/absensi/pulang', methods=['POST'])
@login_required
def absensi_pulang():
    """Submit absensi pulang"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    absensi = Absensi.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).first()
    
    if not absensi:
        flash('Anda belum melakukan absensi masuk hari ini.', 'warning')
        return redirect(url_for('karyawan.absensi'))
    
    if absensi.jam_pulang:
        flash('Anda sudah melakukan absensi pulang hari ini.', 'warning')
        return redirect(url_for('karyawan.absensi'))
    
    lokasi = request.form.get('lokasi')
    latitude = request.form.get('latitude')
    longitude = request.form.get('longitude')
    
    absensi.jam_pulang = datetime.now().time()
    absensi.lokasi_pulang = lokasi
    absensi.latitude_pulang = float(latitude) if latitude else None
    absensi.longitude_pulang = float(longitude) if longitude else None
    
    db.session.commit()
    
    flash('Absensi pulang berhasil dicatat!', 'success')
    return redirect(url_for('karyawan.absensi'))


# ==================== DAILY ACTIVITY ====================

@karyawan_bp.route('/aktivitas')
@login_required
def aktivitas():
    """Halaman daily activity"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    # Aktivitas hari ini
    aktivitas_hari_ini = DailyActivity.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).order_by(DailyActivity.waktu_mulai).all()
    
    return render_template('karyawan/daily_activity.html',
                         karyawan=karyawan,
                         aktivitas=aktivitas_hari_ini)


@karyawan_bp.route('/aktivitas/tambah', methods=['POST'])
@login_required
def aktivitas_tambah():
    """Tambah aktivitas baru"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    # Cek sudah absen masuk
    absensi = Absensi.query.filter_by(
        karyawan_id=karyawan.id,
        tanggal=date.today()
    ).first()
    
    if not absensi:
        flash('Anda harus melakukan absensi masuk terlebih dahulu.', 'warning')
        return redirect(url_for('karyawan.absensi'))
    
    waktu_mulai = datetime.strptime(request.form.get('waktu_mulai'), '%H:%M').time()
    waktu_selesai = request.form.get('waktu_selesai')
    
    aktivitas = DailyActivity(
        karyawan_id=karyawan.id,
        tanggal=date.today(),
        waktu_mulai=waktu_mulai,
        waktu_selesai=datetime.strptime(waktu_selesai, '%H:%M').time() if waktu_selesai else None,
        judul=request.form.get('judul'),
        deskripsi=request.form.get('deskripsi'),
        kategori=request.form.get('kategori'),
        status=request.form.get('status', 'in_progress'),
        prioritas=request.form.get('prioritas', 'normal')
    )
    db.session.add(aktivitas)
    db.session.commit()
    
    flash('Aktivitas berhasil ditambahkan!', 'success')
    return redirect(url_for('karyawan.aktivitas'))


@karyawan_bp.route('/aktivitas/edit/<int:id>', methods=['POST'])
@login_required
def aktivitas_edit(id):
    """Edit aktivitas"""
    aktivitas = DailyActivity.query.get_or_404(id)
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    if aktivitas.karyawan_id != karyawan.id:
        flash('Anda tidak memiliki akses ke aktivitas ini.', 'danger')
        return redirect(url_for('karyawan.aktivitas'))
    
    aktivitas.judul = request.form.get('judul')
    aktivitas.deskripsi = request.form.get('deskripsi')
    aktivitas.kategori = request.form.get('kategori')
    aktivitas.status = request.form.get('status')
    aktivitas.prioritas = request.form.get('prioritas')
    
    waktu_selesai = request.form.get('waktu_selesai')
    if waktu_selesai:
        aktivitas.waktu_selesai = datetime.strptime(waktu_selesai, '%H:%M').time()
    
    db.session.commit()
    
    flash('Aktivitas berhasil diperbarui!', 'success')
    return redirect(url_for('karyawan.aktivitas'))


@karyawan_bp.route('/aktivitas/hapus/<int:id>', methods=['POST'])
@login_required
def aktivitas_hapus(id):
    """Hapus aktivitas"""
    aktivitas = DailyActivity.query.get_or_404(id)
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    if aktivitas.karyawan_id != karyawan.id:
        flash('Anda tidak memiliki akses ke aktivitas ini.', 'danger')
        return redirect(url_for('karyawan.aktivitas'))
    
    db.session.delete(aktivitas)
    db.session.commit()
    
    flash('Aktivitas berhasil dihapus!', 'success')
    return redirect(url_for('karyawan.aktivitas'))


# ==================== TIMELINE & CALENDAR ====================

@karyawan_bp.route('/timeline')
@login_required
def timeline():
    """Timeline aktivitas"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    # Get date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not start_date:
        start_date = (date.today() - timedelta(days=7)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = date.today().strftime('%Y-%m-%d')
    
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # Get activities grouped by date
    activities = DailyActivity.query.filter(
        DailyActivity.karyawan_id == karyawan.id,
        DailyActivity.tanggal >= start,
        DailyActivity.tanggal <= end
    ).order_by(DailyActivity.tanggal.desc(), DailyActivity.waktu_mulai).all()
    
    # Group by date
    grouped = {}
    for act in activities:
        date_str = act.tanggal.strftime('%Y-%m-%d')
        if date_str not in grouped:
            grouped[date_str] = []
        grouped[date_str].append(act)
    
    return render_template('karyawan/timeline.html',
                         karyawan=karyawan,
                         grouped_activities=grouped,
                         start_date=start_date,
                         end_date=end_date)


@karyawan_bp.route('/kalender')
@login_required
def kalender():
    """Kalender aktivitas"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    return render_template('karyawan/calendar.html', karyawan=karyawan)


@karyawan_bp.route('/api/events')
@login_required
def api_events():
    """API untuk calendar events"""
    karyawan = Karyawan.query.filter_by(user_id=current_user.id).first()
    
    start = request.args.get('start')
    end = request.args.get('end')
    
    query = DailyActivity.query.filter_by(karyawan_id=karyawan.id)
    
    if start:
        query = query.filter(DailyActivity.tanggal >= datetime.strptime(start[:10], '%Y-%m-%d').date())
    if end:
        query = query.filter(DailyActivity.tanggal <= datetime.strptime(end[:10], '%Y-%m-%d').date())
    
    activities = query.all()
    
    events = []
    for act in activities:
        color = '#6c757d'  # Default gray
        if act.prioritas == 'urgent':
            color = '#dc3545'  # Red
        elif act.prioritas == 'high':
            color = '#fd7e14'  # Orange
        elif act.status == 'completed':
            color = '#28a745'  # Green
        
        events.append({
            'id': act.id,
            'title': act.judul,
            'start': f"{act.tanggal}T{act.waktu_mulai}",
            'end': f"{act.tanggal}T{act.waktu_selesai}" if act.waktu_selesai else None,
            'color': color,
            'extendedProps': {
                'deskripsi': act.deskripsi,
                'kategori': act.kategori,
                'status': act.status,
                'prioritas': act.prioritas
            }
        })
    
    return jsonify(events)
