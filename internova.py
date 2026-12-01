import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from collections import deque

# =====================================
# 1. DATABASE
# =====================================
koneksi = sqlite3.connect("internova.db")
cursor = koneksi.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS logbook (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal TEXT,
    kegiatan TEXT,
    hasil TEXT,
    kendala TEXT
)
""")
koneksi.commit()


# =====================================
# 2. VARIABEL DAN STRUKTUR DATA
# =====================================
nama_aplikasi = "INTERNOVA"   
id_dipilih = None             
kolom = ["ID", "Tanggal", "Kegiatan", "Hasil Pekerjaan", "Kendala"]  # List

antrean = deque()       
riwayat_hapus = []      


# =====================================
# 3. FUNCTION PROGRAM
# =====================================

def tampilkan_data():
    """Menampilkan semua data dari database ke tabel."""
    for item in tabel.get_children():
        tabel.delete(item)

    cursor.execute("SELECT * FROM logbook ORDER BY id")
    data_logbook = cursor.fetchall()

    for data in data_logbook:
        tabel.insert("", tk.END, values=data)


def bersihkan_form():
    """Mengosongkan semua kotak input."""
    global id_dipilih

    tanggal_entry.delete(0, tk.END)
    kegiatan_entry.delete(0, tk.END)
    hasil_entry.delete(0, tk.END)
    kendala_entry.delete(0, tk.END)
    id_dipilih = None


def tambah_antrean():
    """Mengambil isi form dan memasukkannya ke Queue."""
    tanggal = tanggal_entry.get()
    kegiatan = kegiatan_entry.get()
    hasil = hasil_entry.get()
    kendala = kendala_entry.get()

    if tanggal == "" or kegiatan == "":
        messagebox.showwarning("Peringatan", "Tanggal dan kegiatan harus diisi.")
    else:
        data = (tanggal, kegiatan, hasil, kendala)
        antrean.append(data)

        messagebox.showinfo("Berhasil", "Data berhasil masuk antrean.")
        bersihkan_form()


def proses_antrean():
    """Menyimpan data antrean ke database sesuai urutan masuk."""
    if len(antrean) == 0:
        messagebox.showwarning("Peringatan", "Antrean masih kosong.")
    else:
        while len(antrean) > 0:
            data = antrean.popleft()

            cursor.execute("""
                INSERT INTO logbook (tanggal, kegiatan, hasil, kendala)
                VALUES (?, ?, ?, ?)
            """, data)

        koneksi.commit()
        tampilkan_data()
        messagebox.showinfo("Berhasil", "Data antrean berhasil disimpan.")


def pilih_data(event):
    """Memasukkan data dari baris tabel ke form."""
    global id_dipilih

    pilihan = tabel.selection()

    if pilihan:
        data = tabel.item(pilihan[0], "values")
        id_dipilih = data[0]

        tanggal_entry.delete(0, tk.END)
        kegiatan_entry.delete(0, tk.END)
        hasil_entry.delete(0, tk.END)
        kendala_entry.delete(0, tk.END)

        tanggal_entry.insert(0, data[1])
        kegiatan_entry.insert(0, data[2])
        hasil_entry.insert(0, data[3])
        kendala_entry.insert(0, data[4])


def ubah_data():
    """Mengubah data yang dipilih pada tabel."""
    if id_dipilih is None:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin diubah.")
    elif tanggal_entry.get() == "" or kegiatan_entry.get() == "":
        messagebox.showwarning("Peringatan", "Tanggal dan kegiatan harus diisi.")
    else:
        cursor.execute("""
            UPDATE logbook
            SET tanggal=?, kegiatan=?, hasil=?, kendala=?
            WHERE id=?
        """, (
            tanggal_entry.get(),
            kegiatan_entry.get(),
            hasil_entry.get(),
            kendala_entry.get(),
            id_dipilih
        ))

        koneksi.commit()
        tampilkan_data()
        bersihkan_form()
        messagebox.showinfo("Berhasil", "Data berhasil diubah.")


def hapus_data():
    """Menghapus data terpilih dan menyimpannya ke Stack."""
    pilihan = tabel.selection()

    if not pilihan:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin dihapus.")
    else:
        data = tabel.item(pilihan[0], "values")
        riwayat_hapus.append(data)

        cursor.execute("DELETE FROM logbook WHERE id=?", (data[0],))
        koneksi.commit()

        tampilkan_data()
        bersihkan_form()
        messagebox.showinfo("Berhasil", "Data berhasil dihapus.")


def undo_hapus():
    """Mengembalikan data terakhir yang dihapus."""
    if len(riwayat_hapus) == 0:
        messagebox.showwarning("Peringatan", "Tidak ada data yang bisa dikembalikan.")
    else:
        data = riwayat_hapus.pop()

        cursor.execute("""
            INSERT INTO logbook (id, tanggal, kegiatan, hasil, kendala)
            VALUES (?, ?, ?, ?, ?)
        """, data)

        koneksi.commit()
        tampilkan_data()
        messagebox.showinfo("Berhasil", "Data terakhir berhasil dikembalikan.")


def cari_data():
    """Mencari data berdasarkan tanggal."""
    kata_cari = tanggal_entry.get()

    if kata_cari == "":
        messagebox.showwarning("Peringatan", "Masukkan tanggal yang ingin dicari.")
    else:
        for item in tabel.get_children():
            tabel.delete(item)

        cursor.execute(
            "SELECT * FROM logbook WHERE tanggal LIKE ? ORDER BY id",
            ("%" + kata_cari + "%",)
        )

        hasil_cari = cursor.fetchall()

        for data in hasil_cari:
            tabel.insert("", tk.END, values=data)

        if len(hasil_cari) == 0:
            messagebox.showinfo("Informasi", "Data tidak ditemukan.")


# =====================================
# 4. GUI PROGRAMMING
# =====================================
jendela = tk.Tk()
jendela.title("INTERNOVA - Logbook Magang")
jendela.geometry("1050x650")
jendela.minsize(900, 580)
jendela.configure(bg="#F4F6F7")

# Gaya tabel
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background="white",
    fieldbackground="white",
    rowheight=30,
    font=("Arial", 10)
)
style.configure(
    "Treeview.Heading",
    background="#E5E7E9",
    font=("Arial", 10, "bold")
)

# Judul dan subjudul
judul = tk.Label(
    jendela,
    text=nama_aplikasi,
    font=("Arial", 24, "bold"),
    fg="#34495E",
    bg="#F4F6F7"
)
judul.pack(pady=(25, 5))

subjudul = tk.Label(
    jendela,
    text="Sistem Monitoring Logbook Harian Mahasiswa Magang",
    font=("Arial", 12),
    fg="#333333",
    bg="#F4F6F7"
)
subjudul.pack(pady=(0, 18))


# =====================================
# 5. FORM LOGBOOK
# =====================================
form = tk.LabelFrame(
    jendela,
    text="Form Logbook",
    font=("Arial", 10),
    bg="#F4F6F7",
    padx=15,
    pady=12
)
form.pack(fill="x", padx=30, pady=5)

tk.Label(form, text="Tanggal", bg="#F4F6F7").grid(row=0, column=0, padx=8, pady=7, sticky="w")
tanggal_entry = tk.Entry(form, width=35)
tanggal_entry.grid(row=0, column=1, padx=8, pady=7, sticky="w")

tk.Label(form, text="Kegiatan", bg="#F4F6F7").grid(row=1, column=0, padx=8, pady=7, sticky="w")
kegiatan_entry = tk.Entry(form, width=35)
kegiatan_entry.grid(row=1, column=1, padx=8, pady=7, sticky="w")

tk.Label(form, text="Hasil Pekerjaan", bg="#F4F6F7").grid(row=2, column=0, padx=8, pady=7, sticky="w")
hasil_entry = tk.Entry(form, width=35)
hasil_entry.grid(row=2, column=1, padx=8, pady=7, sticky="w")

tk.Label(form, text="Kendala", bg="#F4F6F7").grid(row=3, column=0, padx=8, pady=7, sticky="w")
kendala_entry = tk.Entry(form, width=35)
kendala_entry.grid(row=3, column=1, padx=8, pady=7, sticky="w")


# =====================================
# 6. TOMBOL PROGRAM
# =====================================
area_tombol = tk.Frame(jendela, bg="#F4F6F7")
area_tombol.pack(pady=12)


def buat_tombol(teks, fungsi, warna, baris, kolom_tombol):
    """Membuat tombol dengan ukuran dan bentuk yang sama."""
    tombol = tk.Button(
        area_tombol,
        text=teks,
        command=fungsi,
        bg=warna,
        font=("Arial", 10),
        width=17,
        relief="raised",
        padx=5,
        pady=5
    )
    tombol.grid(row=baris, column=kolom_tombol, padx=5, pady=5)


buat_tombol("Tambah Antrean", tambah_antrean, "#A9D6B5", 0, 0)
buat_tombol("Proses Antrean", proses_antrean, "#A9CFE8", 0, 1)
buat_tombol("Ubah Data", ubah_data, "#D5B5E5", 0, 2)
buat_tombol("Hapus Data", hapus_data, "#E9A6A6", 0, 3)
buat_tombol("Undo Hapus", undo_hapus, "#F4C58A", 0, 4)

buat_tombol("Bersihkan", bersihkan_form, "#D5D8DC", 1, 0)
buat_tombol("Cari Tanggal", cari_data, "#A9CFE8", 1, 1)
buat_tombol("Tampilkan Semua", tampilkan_data, "#A9CFE8", 1, 2)


# =====================================
# 7. TABEL DATA LOGBOOK
# =====================================
area_tabel = tk.Frame(jendela)
area_tabel.pack(fill="both", expand=True, padx=30, pady=(10, 20))

tabel = ttk.Treeview(
    area_tabel,
    columns=kolom,
    show="headings"
)

# Perulangan untuk membuat judul dan ukuran kolom
lebar_kolom = [55, 130, 230, 250, 220]

for i in range(len(kolom)):
    tabel.heading(kolom[i], text=kolom[i])
    tabel.column(kolom[i], width=lebar_kolom[i], anchor="center")

scrollbar = ttk.Scrollbar(area_tabel, orient="vertical", command=tabel.yview)
tabel.configure(yscrollcommand=scrollbar.set)

tabel.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Saat baris tabel dipilih, data masuk ke form
tabel.bind("<<TreeviewSelect>>", pilih_data)

# Menampilkan data saat aplikasi dibuka
tampilkan_data()

# Menjalankan aplikasi
jendela.mainloop()
koneksi.close()
