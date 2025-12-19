from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
from app import db
from app.models import Karyawan, Absensi, DailyActivity
from app.utils.decorators import hrd_required
from datetime import datetime, date, timedelta
import pandas as pd
from io import BytesIO

hrd_bp = Blueprint('hrd', __name__)


@hrd_bp.route('/dashboard')
@login_required
@hrd_required
def dashboard():
    """Dashboard HRD/Leader"""
    total_karyawan = Karyawan.query.filter_by(status='aktif').count()
    total_hadir_hari_ini = Absensi.query.filter_by(tanggal=date.today()).count()
    
    # Karyawan yang belum absen hari ini
    karyawan_hadir_ids = [a.karyawan_id for a in Absensi.query.filter_by(tanggal=date.today()).all()]
    belum_absen = Karyawan.query.filter(
        Karyawan.status == 'aktif',
        ~Karyawan.id.in_(karyawan_hadir_ids) if karyawan_hadir_ids else True
    ).count()
    
    # Aktivitas hari ini
    total_aktivitas = DailyActivity.query.filter_by(tanggal=date.today()).count()
    
    # Absensi terbaru
    absensi_terbaru = Absensi.query.filter_by(tanggal=date.today()).order_by(Absensi.jam_masuk.desc()).limit(10).all()
    
    return render_template('hrd/dashboard.html',
                         total_karyawan=total_karyawan,
                         total_hadir=total_hadir_hari_ini,
                         belum_absen=belum_absen,
                         total_aktivitas=total_aktivitas,
                         absensi_terbaru=absensi_terbaru)


@hrd_bp.route('/karyawan')
@login_required
@hrd_required
def karyawan_list():
    """Daftar karyawan (view only)"""
    karyawan = Karyawan.query.filter_by(status='aktif').all()
    return render_template('hrd/karyawan_list.html', karyawan=karyawan)


@hrd_bp.route('/karyawan/<int:id>')
@login_required
@hrd_required
def karyawan_detail(id):
    """Detail karyawan"""
    karyawan = Karyawan.query.get_or_404(id)
    
    # Absensi 30 hari terakhir
    absensi = Absensi.query.filter(
        Absensi.karyawan_id == karyawan.id,
        Absensi.tanggal >= date.today() - timedelta(days=30)
    ).order_by(Absensi.tanggal.desc()).all()
    
    # Daily activities 30 hari terakhir
    activities = DailyActivity.query.filter(
        DailyActivity.karyawan_id == karyawan.id,
        DailyActivity.tanggal >= date.today() - timedelta(days=30)
    ).order_by(DailyActivity.tanggal.desc()).all()
    
    return render_template('hrd/karyawan_detail.html',
                         karyawan=karyawan,
                         absensi=absensi,
                         activities=activities)


@hrd_bp.route('/laporan/absensi')
@login_required
@hrd_required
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
    
    return render_template('hrd/laporan_absensi.html',
                         absensi=absensi,
                         karyawan_list=karyawan_list,
                         start_date=start_date,
                         end_date=end_date,
                         selected_karyawan=karyawan_id)


@hrd_bp.route('/laporan/aktivitas')
@login_required
@hrd_required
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
    
    return render_template('hrd/laporan_aktivitas.html',
                         activities=activities,
                         karyawan_list=karyawan_list,
                         start_date=start_date,
                         end_date=end_date,
                         selected_karyawan=karyawan_id)


@hrd_bp.route('/laporan/export/absensi')
@login_required
@hrd_required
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
    
    data = []
    for a in absensi_list:
        data.append({
            'Tanggal': a.tanggal.strftime('%Y-%m-%d'),
            'Nama Karyawan': a.karyawan.nama,
            'NIP': a.karyawan.nip,
            'Jam Masuk': a.jam_masuk.strftime('%H:%M') if a.jam_masuk else '-',
            'Jam Pulang': a.jam_pulang.strftime('%H:%M') if a.jam_pulang else '-',
            'Tipe Kehadiran': a.tipe_kehadiran,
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
