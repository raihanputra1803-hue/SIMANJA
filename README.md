# SIMANJA

SIMANJA adalah singkatan dari Sistem Informasi Manajemen Kerja.

SIMANJA adalah sistem informasi yang dirancang untuk membantu perusahaan dalam mengelola dan memantau berbagai aspek dari operasional perusahaan, termasuk manajemen karyawan, absensi, dan aktivitas kerja (daily activity).

## Fitur Utama

1. **Manajemen Karyawan**: Admin dapat menambahkan, mengedit, menghapus, dan melihat data karyawan.
2. **Absensi**: Karyawan dapat melakukan absensi secara manual (WFO, WFH, WFA) dengan pelacakan lokasi. Form absensi tersedia untuk jam masuk dan jam pulang.
3. **Aktivitas Kerja (Daily Activity)**: Karyawan dapat mencatat aktivitas harian mereka. Data ditampilkan dalam bentuk timeline dan kalender, dapat diakses oleh Admin, HRD, dan Leader.
4. **Laporan**: Laporan absensi dan aktivitas dapat dilihat, dicetak, dan diekspor ke format Excel.

## Teknologi

Aplikasi ini dibangun dengan:
- **Python** (Flask Framework)
- **MySQL / MariaDB** (Database)
- **Bootstrap** (Frontend dengan Dark Mode)
- **Docker Compose** (Containerization)

## Prasyarat

Sebelum menjalankan aplikasi, pastikan Anda telah menginstal:
- [Docker](https://www.docker.com/) dan [Docker Compose](https://docs.docker.com/compose/) (Disarankan)
- Atau untuk instalasi manual:
    - Python 3.11+
    - MySQL Server

## Cara Instalasi dan Menjalankan

### Metoda 1: Menggunakan Docker (Disarankan)

Cara termudah untuk menjalankan SIMANJA adalah menggunakan Docker Compose. Aplikasi dan database akan berjalan dalam container yang terisolasi.

1. Clone repository ini atau unduh source code.
2. Buka terminal di direktori root project.
3. Jalankan perintah berikut:
   ```bash
   docker-compose up --build
   ```
4. Tunggu hingga proses build selesai dan container berjalan (Status `healthy` pada log database).
5. Akses aplikasi di browser melalui: `http://localhost:5000`

### Metoda 2: Instalasi Manual

Jika Anda tidak menggunakan Docker, ikuti langkah berikut:

1. **Setup Database**:
   - Pastikan MySQL server berjalan.
   - Buat database dengan nama `simanja_db`.
   - Pastikan user database memiliki akses. Default konfigurasi (`config.py`) menggunakan:
     - User: `simanja`
     - Password: `simanja123`
     - Host: `localhost`
   - *Opsional*: Anda dapat mengatur environment variable `DATABASE_URL` untuk menyesuaikan koneksi database.

2. **Setup Environment Python**:
   ```bash
   # Buat virtual environment
   python -m venv venv

   # Aktifkan virtual environment
   # Windows (Powershell):
   .\venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan Aplikasi**:
   ```bash
   python run.py
   ```
5. Akses aplikasi di `http://localhost:5000`.

## Akun Default

Saat aplikasi pertama kali dijalankan, sistem akan otomatis membuat akun Administrator jika belum ada.

- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@simanja.com`

## Struktur Folder

```
SIMANJA
├── app
│   ├── static          # File statis (CSS, JS, Gambar)
│   ├── templates       # Template HTML (Jinja2)
│   ├── models          # Model Database
│   ├── routes          # Route / Controller
│   ├── utils           # Utility functions
│   └── __init__.py     # App Factory & DB Init
├── config.py           # Konfigurasi Aplikasi
├── requirements.txt    # Daftar dependensi Python
├── docker-compose.yml  # Konfigurasi Docker
└── README.md
```

## Stakeholder

User yang terlibat dalam sistem ini:
1. **Admin**: Mengelola user, karyawan, dan konfigurasi sistem.
2. **HRD**: Memantau absensi dan laporan.
3. **Leader**: Memantau aktivitas tim.
4. **Karyawan**: Melakukan absensi dan input daily activity.
