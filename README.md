# Website Akademik Flask - Form Flask-WTF

## Menjalankan proyek
1. Buat dan aktifkan virtual environment.
2. Instal dependensi: `pip install -r requirements.txt`
3. Jalankan: `python app.py`
4. Buka `http://127.0.0.1:5000/`

## Halaman
- `/` : profil akademik
- `/kontak` : form kontak publik
- `/admin` : dashboard admin dan form tambah mata kuliah

## Penerapan tugas
- Dua form menggunakan Flask-WTF: ContactForm dan MataKuliahForm.
- Validator: DataRequired, Length, Email, NumberRange, Regexp, dan AnyOf.
- CSRFProtect aktif pada aplikasi; setiap form menampilkan `form.hidden_tag()`.
- Error validasi ditampilkan di bawah field. Nilai yang valid tetap terisi karena field dirender kembali dari objek form.
- Setelah POST sukses, aplikasi menjalankan redirect (PRG) dan flash message.
- Form menggunakan kelas Bootstrap 5.

Catatan: data mata kuliah dan pesan kontak disimpan dalam list Python di memori. Data akan kembali ke kondisi awal ketika server dimulai ulang. Ini cukup untuk demonstrasi form, bukan penyimpanan permanen.
