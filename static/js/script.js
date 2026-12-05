// Pencarian nama/kode mata kuliah dan filter semester pada halaman profil.
document.addEventListener("DOMContentLoaded", () => {
    const inputCari = document.querySelector("#inputPencarian");
    const filterSemester = document.querySelector("#filterSemester");
    const tabel = document.querySelector("#tabelMataKuliah");
    const tombolTabel = document.querySelector("#tombolTabel");
    const wadahTabel = document.querySelector("#wadahTabel");

    if (inputCari && filterSemester && tabel) {
        const baris = Array.from(tabel.querySelectorAll("tr"));
        function filterData() {
            const kata = inputCari.value.toLowerCase().trim();
            const semester = filterSemester.value;
            baris.forEach((tr) => {
                const teks = tr.textContent.toLowerCase();
                const cocokKata = teks.includes(kata);
                const cocokSemester = semester === "semua" || tr.cells[3]?.textContent.trim() === semester;
                tr.hidden = !(cocokKata && cocokSemester);
            });
        }
        inputCari.addEventListener("input", filterData);
        filterSemester.addEventListener("change", filterData);
    }

    if (tombolTabel && wadahTabel) {
        tombolTabel.addEventListener("click", () => {
            const disembunyikan = wadahTabel.classList.toggle("d-none");
            tombolTabel.textContent = disembunyikan ? "Tampilkan Tabel" : "Sembunyikan Tabel";
        });
    }

    // Form tambah data bekerja di browser. Data ini belum disimpan ke server/database.
    const tombolForm = document.querySelector("#tombolForm");
    const wadahForm = document.querySelector("#wadahForm");
    const form = document.querySelector("#formMataKuliah");
    if (tombolForm && wadahForm && form && tabel) {
        tombolForm.addEventListener("click", () => {
            wadahForm.classList.toggle("d-none");
            tombolForm.textContent = wadahForm.classList.contains("d-none") ? "+ Tambah Mata Kuliah" : "− Tutup Form";
        });
        form.addEventListener("submit", (event) => {
            event.preventDefault();
            const kode = document.querySelector("#kode").value.trim();
            const nama = document.querySelector("#nama").value.trim();
            const semester = document.querySelector("#semester").value;
            const sks = Number(document.querySelector("#sks").value);
            const nilai = document.querySelector("#nilai").value;
            const pesan = document.querySelector("#pesanForm");
            if (!kode || !nama || !semester || !nilai || !Number.isInteger(sks) || sks < 1 || sks > 6) {
                pesan.textContent = "Mohon isi semua kolom dengan benar.";
                pesan.className = "mt-3 mb-0 fw-bold text-danger";
                return;
            }
            const bobot = { A: 4, AB: 3.5, B: 3 }[nilai];
            const row = tabel.insertRow();
            row.className = "baris-hasil";
            row.innerHTML = `<td>${tabel.rows.length}</td><td></td><td></td><td></td><td></td><td></td><td>${(sks * bobot).toFixed(2)}</td>`;
            row.cells[1].textContent = kode;
            row.cells[2].textContent = nama;
            row.cells[3].textContent = semester;
            row.cells[4].textContent = sks;
            const badge = document.createElement("span");
            badge.className = `badge ${{A: "badge-a", AB: "badge-ab", B: "badge-b"}[nilai]}`;
            badge.textContent = nilai;
            row.cells[5].appendChild(badge);
            document.querySelector("#totalMataKuliah").textContent = tabel.rows.length;
            const totalSks = Array.from(tabel.rows).reduce((total, tr) => total + Number(tr.cells[4]?.textContent || 0), 0);
            document.querySelector("#totalSKS").textContent = totalSks;
            pesan.textContent = "Mata kuliah berhasil ditambahkan ke tabel.";
            pesan.className = "mt-3 mb-0 fw-bold text-success";
            form.reset();
            if (inputCari) inputCari.value = "";
            if (filterSemester) filterSemester.value = "semua";
            if (baris.length) baris.forEach((tr) => tr.hidden = false);
        });
    }
});
