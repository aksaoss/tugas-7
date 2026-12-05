import os
# [TAHAP 4] Tambahkan 'timedelta' untuk mengatur masa berlaku (kedaluwarsa) token JWT
from datetime import timedelta
from functools import wraps
# [TAHAP 4] Tambahkan 'jsonify' untuk mengembalikan respons data berformat JSON standar pada API
from flask import (
    Flask, render_template, redirect, url_for, flash, request, session, abort, jsonify
)
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import (
    StringField, PasswordField, TextAreaField, IntegerField, SelectField, SubmitField
)
from wtforms.validators import (
    DataRequired, Length, Email, NumberRange, Regexp, AnyOf
)
from werkzeug.security import generate_password_hash, check_password_hash
# [TAHAP 4] Impor modul utama Flask-JWT-Extended untuk autentikasi API berbasis token
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "kunci-rahasia-development-ganti-untuk-produksi"
)
# [TAHAP 4] Konfigurasi kunci rahasia penandatangan JWT dan batas waktu berlaku token (1 jam)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "kunci-jwt-development-ganti-untuk-produksi"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)

# Perlindungan CSRF aktif untuk seluruh form Flask-WTF.
csrf = CSRFProtect(app)
# [TAHAP 4] Inisialisasi ekstensi JWTManager pada aplikasi Flask
jwt = JWTManager(app)

# Data akun pengguna disimpan sementara dalam dictionary dengan password ter-hash
USERS = {
    "admin": {
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "nama_lengkap": "Administrator Akademik"
    },
    "mahasiswa": {
        "password": generate_password_hash("mhs12345"),
        "role": "mahasiswa",
        "nama_lengkap": "Mahasiswa Informatika"
    }
}

# Data akademik disimpan dalam list Python (sementara/in-memory).
daftar_mata_kuliah = [
    {"kode": "14823393", "nama": "Interaksi Manusia Komputer", "semester": 2, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823153", "nama": "Teknologi Informasi dan Aplikasi Bisnis Berkembang", "semester": 2, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823192", "nama": "Arsitektur dan Organisasi Komputer", "semester": 2, "sks": 2, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823333", "nama": "Algoritma dan Struktur Data", "semester": 2, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823313", "nama": "Sistem Basis Data", "semester": 2, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823372", "nama": "Statistika dan Probabilitas", "semester": 2, "sks": 2, "nilai": "B", "bobot": 3.0},
    {"kode": "14823274", "nama": "Pemrograman Berorientasi Objek", "semester": 2, "sks": 4, "nilai": "A", "bobot": 4.0},
    {"kode": "14823532", "nama": "Bahasa Inggris", "semester": 1, "sks": 2, "nilai": "A", "bobot": 4.0},
    {"kode": "14823012", "nama": "Etika Pengembangan Teknologi Siber", "semester": 1, "sks": 2, "nilai": "A", "bobot": 4.0},
    {"kode": "14823323", "nama": "Dasar Pemrograman", "semester": 1, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823202", "nama": "Sistem Operasi", "semester": 1, "sks": 2, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823352", "nama": "Matematika Diskrit", "semester": 1, "sks": 2, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823342", "nama": "Aljabar Linier", "semester": 1, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823103", "nama": "Konsep dan Fondasi Sistem Informasi", "semester": 1, "sks": 3, "nilai": "AB", "bobot": 3.5},
    {"kode": "14823362", "nama": "Kalkulus", "semester": 1, "sks": 2, "nilai": "B", "bobot": 3.0},
]

# Pesan kontak juga disimpan sementara dalam list Python.
pesan_masuk = []


# ==============================================================================
# DECORATOR AUTENTIKASI & OTORISASI BERBASIS PERAN (RBAC)
# ==============================================================================
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Silakan login terlebih dahulu untuk mengakses halaman tersebut.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[
        DataRequired(message="Username wajib diisi."),
        Length(min=3, max=50, message="Username harus terdiri dari 3 sampai 50 karakter.")
    ])
    password = PasswordField("Password", validators=[
        DataRequired(message="Password wajib diisi.")
    ])
    submit = SubmitField("Masuk")


class ContactForm(FlaskForm):
    nama = StringField("Nama", validators=[
        DataRequired(message="Nama wajib diisi."),
        Length(min=3, max=60, message="Nama harus terdiri dari 3 sampai 60 karakter.")
    ])
    email = StringField("Email", validators=[
        DataRequired(message="Email wajib diisi."),
        Email(message="Masukkan alamat email yang valid.")
    ])
    subjek = StringField("Subjek", validators=[
        DataRequired(message="Subjek wajib diisi."),
        Length(min=4, max=100, message="Subjek harus terdiri dari 4 sampai 100 karakter.")
    ])
    pesan = TextAreaField("Pesan", validators=[
        DataRequired(message="Pesan wajib diisi."),
        Length(min=10, max=1000, message="Pesan harus terdiri dari 10 sampai 1000 karakter.")
    ])
    submit = SubmitField("Kirim Pesan")


class MataKuliahForm(FlaskForm):
    kode = StringField("Kode Mata Kuliah", validators=[
        DataRequired(message="Kode wajib diisi."),
        Length(min=4, max=15, message="Kode harus terdiri dari 4 sampai 15 karakter."),
        Regexp(r"^[A-Za-z0-9-]+$", message="Kode hanya boleh berisi huruf, angka, dan tanda hubung.")
    ])
    nama = StringField("Nama Mata Kuliah", validators=[
        DataRequired(message="Nama mata kuliah wajib diisi."),
        Length(min=3, max=100, message="Nama harus terdiri dari 3 sampai 100 karakter.")
    ])
    semester = IntegerField("Semester", validators=[
        DataRequired(message="Semester wajib diisi."),
        NumberRange(min=1, max=14, message="Semester harus berada pada rentang 1 sampai 14.")
    ])
    sks = IntegerField("Jumlah SKS", validators=[
        DataRequired(message="Jumlah SKS wajib diisi."),
        NumberRange(min=1, max=6, message="SKS harus berada pada rentang 1 sampai 6.")
    ])
    nilai = SelectField("Nilai", choices=[
        ("", "Pilih nilai"), ("A", "A"), ("AB", "AB"), ("B", "B"),
        ("BC", "BC"), ("C", "C"), ("D", "D"), ("E", "E")
    ], validators=[
        DataRequired(message="Silakan pilih nilai."),
        AnyOf(["A", "AB", "B", "BC", "C", "D", "E"],
              message="Pilihan nilai tidak valid.")
    ])
    submit = SubmitField("Simpan Mata Kuliah")


def hitung_ringkasan(data):
    total_sks = sum(item["sks"] for item in data)
    total_mutu = sum(item["sks"] * item["bobot"] for item in data)
    ipk = total_mutu / total_sks if total_sks else 0
    return {
        "jumlah_mk": len(data),
        "total_sks": total_sks,
        "total_mutu": total_mutu,
        "ipk": f"{ipk:.2f}"
    }


# ==============================================================================
# RUTE WEB (BERBASIS SESSION)
# ==============================================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        if session.get("role") == "admin":
            return redirect(url_for("dashboard"))
        return redirect(url_for("index"))

    form = LoginForm()
    if form.validate_on_submit():
        u = form.username.data.strip()
        p = form.password.data
        user = USERS.get(u)

        if user and check_password_hash(user["password"], p):
            session.clear()
            session["username"] = u
            session["role"] = user["role"]
            flash(f"Login berhasil! Selamat datang, {user['nama_lengkap']}.", "success")

            if user["role"] == "admin":
                return redirect(url_for("dashboard"))
            return redirect(url_for("index"))

        flash("Username atau password salah.", "danger")

    return render_template("login.html", form=form, active_page="login")


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah berhasil logout.", "info")
    return redirect(url_for("login"))


@app.route("/")
def index():
    ringkasan = hitung_ringkasan(daftar_mata_kuliah)
    return render_template(
        "index.html", mata_kuliah=daftar_mata_kuliah,
        ringkasan=ringkasan, active_page="profil"
    )


@app.route("/admin")
@login_required
@role_required("admin")
def dashboard():
    ringkasan = hitung_ringkasan(daftar_mata_kuliah)
    form = MataKuliahForm()
    return render_template(
        "dashboard.html", mata_kuliah=daftar_mata_kuliah,
        ringkasan=ringkasan, active_page="dashboard", form=form
    )


@app.route("/admin/mata-kuliah/tambah", methods=["POST"])
@login_required
@role_required("admin")
def tambah_mata_kuliah():
    form = MataKuliahForm()
    if form.validate_on_submit():
        kode = form.kode.data.strip()
        if any(mk["kode"].lower() == kode.lower() for mk in daftar_mata_kuliah):
            form.kode.errors.append("Kode mata kuliah tersebut sudah digunakan.")
        else:
            bobot_nilai = {"A": 4.0, "AB": 3.5, "B": 3.0, "BC": 2.5,
                           "C": 2.0, "D": 1.0, "E": 0.0}
            daftar_mata_kuliah.append({
                "kode": kode,
                "nama": form.nama.data.strip(),
                "semester": form.semester.data,
                "sks": form.sks.data,
                "nilai": form.nilai.data,
                "bobot": bobot_nilai[form.nilai.data]
            })
            flash("Mata kuliah berhasil ditambahkan.", "success")
            # PRG: setelah POST sukses, redirect ke GET dashboard.
            return redirect(url_for("dashboard"))

    flash("Periksa kembali isian form. Ada data yang belum sesuai.", "danger")
    ringkasan = hitung_ringkasan(daftar_mata_kuliah)
    return render_template(
        "dashboard.html", mata_kuliah=daftar_mata_kuliah,
        ringkasan=ringkasan, active_page="dashboard", form=form
    ), 400


@app.route("/kontak", methods=["GET", "POST"])
def kontak():
    form = ContactForm()
    if form.validate_on_submit():
        pesan_masuk.append({
            "nama": form.nama.data.strip(),
            "email": form.email.data.strip(),
            "subjek": form.subjek.data.strip(),
            "pesan": form.pesan.data.strip()
        })
        flash("Pesan berhasil dikirim. Terima kasih telah menghubungi kami.", "success")
        # PRG: setelah POST sukses, redirect ke GET kontak.
        return redirect(url_for("kontak"))

    if request.method == "POST":
        flash("Pesan belum dapat dikirim. Periksa kesalahan pada form.", "danger")

    return render_template("contact.html", form=form, active_page="kontak")


# ==============================================================================
# [TAHAP 4] REST API BERBASIS TOKEN JWT (STATELESS)
# ==============================================================================
@app.post("/api/login")
@csrf.exempt
def api_login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = USERS.get(username)
    if not user or not check_password_hash(user["password"], password):
        return jsonify({"msg": "Username atau password salah"}), 401

    access_token = create_access_token(
        identity=username,
        additional_claims={
            "role": user["role"],
            "nama_lengkap": user["nama_lengkap"]
        }
    )
    return jsonify({
        "msg": "Login API berhasil",
        "access_token": access_token,
        "role": user["role"]
    }), 200


@app.get("/api/transkrip")
@jwt_required()
def api_transkrip():
    current_user = get_jwt_identity()
    claims = get_jwt()
    ringkasan = hitung_ringkasan(daftar_mata_kuliah)

    return jsonify({
        "pengguna": {
            "username": current_user,
            "role": claims.get("role"),
            "nama_lengkap": claims.get("nama_lengkap")
        },
        "ringkasan_akademik": ringkasan,
        "daftar_mata_kuliah": daftar_mata_kuliah
    }), 200


@app.errorhandler(403)
def akses_ditolak(error):
    return (
        "<div style='font-family:sans-serif;text-align:center;margin-top:80px;'>"
        "<h1>403 - Akses Ditolak (Forbidden)</h1>"
        "<p>Maaf, peran akun Anda tidak memiliki izin untuk membuka halaman ini.</p>"
        f"<a href='{url_for('index')}'>Kembali ke Halaman Profil</a>"
        "</div>",
        403,
    )


if __name__ == "__main__":
    app.run(debug=True)