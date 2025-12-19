from app import db
from datetime import datetime


class Karyawan(db.Model):
    """Model untuk data karyawan"""
    __tablename__ = 'karyawan'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    nip = db.Column(db.String(20), unique=True, nullable=False)  # Nomor Induk Pegawai
    nama = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telepon = db.Column(db.String(20))
    jabatan = db.Column(db.String(100))
    departemen = db.Column(db.String(100))
    tanggal_bergabung = db.Column(db.Date)
    alamat = db.Column(db.Text)
    foto = db.Column(db.String(255))
    status = db.Column(db.String(20), default='aktif')  # aktif, nonaktif
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    absensi = db.relationship('Absensi', backref='karyawan', lazy='dynamic')
    daily_activities = db.relationship('DailyActivity', backref='karyawan', lazy='dynamic')
    
    def get_total_hadir(self, start_date=None, end_date=None):
        """Hitung total kehadiran"""
        query = self.absensi
        if start_date:
            query = query.filter(Absensi.tanggal >= start_date)
        if end_date:
            query = query.filter(Absensi.tanggal <= end_date)
        return query.count()
    
    def __repr__(self):
        return f'<Karyawan {self.nama}>'


# Import untuk relationship
from app.models.absensi import Absensi
