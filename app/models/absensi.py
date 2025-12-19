from app import db
from datetime import datetime, date


class Absensi(db.Model):
    """Model untuk absensi karyawan"""
    __tablename__ = 'absensi'
    
    id = db.Column(db.Integer, primary_key=True)
    karyawan_id = db.Column(db.Integer, db.ForeignKey('karyawan.id'), nullable=False)
    tanggal = db.Column(db.Date, nullable=False, default=date.today)
    jam_masuk = db.Column(db.Time)
    jam_pulang = db.Column(db.Time)
    tipe_kehadiran = db.Column(db.String(10), nullable=False)  # WFO, WFH, WFA
    lokasi_masuk = db.Column(db.String(255))  # Koordinat atau alamat
    lokasi_pulang = db.Column(db.String(255))
    latitude_masuk = db.Column(db.Float)
    longitude_masuk = db.Column(db.Float)
    latitude_pulang = db.Column(db.Float)
    longitude_pulang = db.Column(db.Float)
    keterangan = db.Column(db.Text)
    status = db.Column(db.String(20), default='hadir')  # hadir, izin, sakit, cuti
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_durasi_kerja(self):
        """Hitung durasi kerja dalam jam"""
        if self.jam_masuk and self.jam_pulang:
            masuk = datetime.combine(self.tanggal, self.jam_masuk)
            pulang = datetime.combine(self.tanggal, self.jam_pulang)
            durasi = pulang - masuk
            return round(durasi.total_seconds() / 3600, 2)
        return None
    
    def is_completed(self):
        """Cek apakah sudah absen pulang"""
        return self.jam_pulang is not None
    
    def __repr__(self):
        return f'<Absensi {self.karyawan_id} - {self.tanggal}>'
