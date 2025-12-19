from app import db
from datetime import datetime, date


class DailyActivity(db.Model):
    """Model untuk aktivitas harian karyawan"""
    __tablename__ = 'daily_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    karyawan_id = db.Column(db.Integer, db.ForeignKey('karyawan.id'), nullable=False)
    tanggal = db.Column(db.Date, nullable=False, default=date.today)
    waktu_mulai = db.Column(db.Time, nullable=False)
    waktu_selesai = db.Column(db.Time)
    judul = db.Column(db.String(200), nullable=False)
    deskripsi = db.Column(db.Text)
    kategori = db.Column(db.String(50))  # meeting, development, testing, dokumentasi, dll
    status = db.Column(db.String(20), default='in_progress')  # in_progress, completed, pending
    prioritas = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_durasi(self):
        """Hitung durasi aktivitas dalam menit"""
        if self.waktu_mulai and self.waktu_selesai:
            mulai = datetime.combine(self.tanggal, self.waktu_mulai)
            selesai = datetime.combine(self.tanggal, self.waktu_selesai)
            durasi = selesai - mulai
            return round(durasi.total_seconds() / 60)
        return None
    
    def __repr__(self):
        return f'<DailyActivity {self.judul} - {self.tanggal}>'
