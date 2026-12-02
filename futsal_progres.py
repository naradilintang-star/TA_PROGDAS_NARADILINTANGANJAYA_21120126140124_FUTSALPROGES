"""Futsal Progress — jalankan dengan python futsal_progress.py."""
import csv
import math
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
ojojoj
FILE = Path(__file__).with_name("sesi_futsal.csv")
TARGET_DRIBEL = 16
TARGET_UMPAN = 9
PEMAIN = ("Andi", "Bima", "Raka")
CONTOH = [
    ("Andi", "2026-11-21", 18, 6),
    ("Andi", "2026-11-22", 15, 8),
]


def baca_sesi():
    if not FILE.exists():
        return []
    with FILE.open(newline="", encoding="utf-8") as file:
        return [(nama, tanggal, float(detik), int(umpan))
                for nama, tanggal, detik, umpan in csv.reader(file)]


def validasi(tanggal, detik, umpan):
    tanggal = date.fromisoformat(tanggal.strip()).isoformat()
    detik = float(detik.replace(",", "."))
    umpan = int(umpan)
    if not math.isfinite(detik) or detik <= 0 or not 0 <= umpan <= 10:
        raise ValueError
    return tanggal, detik, umpan


def perubahan(selisih, satuan):
    if selisih == 0:
        return "tetap"
    status = "membaik" if selisih > 0 else "menurun"
    return f"{status} {abs(selisih):g} {satuan}"


def ringkasan(sesi):
    if not sesi:
        return "Belum ada sesi untuk pemain ini."
    _, _, detik, umpan = sesi[-1]
    status_dribel = "tercapai" if detik <= TARGET_DRIBEL else "belum tercapai"
    status_umpan = "tercapai" if umpan >= TARGET_UMPAN else "belum tercapai"
    hasil = (
        f"Dribel  {detik:g} detik · Target {status_dribel}\n"
        f"Umpan  {umpan}/10 · Target {status_umpan}"
    )
    if len(sesi) == 1:
        return hasil + "\nPerlu satu sesi lagi untuk melihat perkembangan."
    _, _, awal_detik, awal_umpan = sesi[0]
    dribel = perubahan(round(awal_detik - detik, 3), "detik")
    passing = perubahan(umpan - awal_umpan, "umpan")
    return hasil + f"\nDari sesi awal · Dribel {dribel}, akurasi {passing}."


def utama():
    root = tk.Tk()
    root.title("Futsal Progress")
    root.minsize(610, 490)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Judul.TLabel", font=("TkDefaultFont", 22, "bold"),
                    foreground="#145C47")
    style.configure("Treeview", rowheight=26)

    try:
        data = baca_sesi()
    except (OSError, ValueError) as error:
        messagebox.showerror("Gagal membaca data", str(error), parent=root)
        root.destroy()
        return

    halaman = ttk.Frame(root, padding=20)
    halaman.pack(fill="both", expand=True)
    ttk.Label(halaman, text="Futsal Progress", style="Judul.TLabel").pack(anchor="w")
    ttk.Label(halaman, text="Target tetap · Dribel ≤ 16 detik · Umpan tepat ≥ 9 dari 10"
              ).pack(anchor="w", pady=(4, 12))

    form = ttk.LabelFrame(halaman, text="Catat sesi latihan", padding=10)
    form.pack(fill="x")
    nama = tk.StringVar(value=PEMAIN[0])
    tanggal = tk.StringVar(value=date.today().isoformat())
    detik = tk.StringVar()
    umpan = tk.StringVar()
    pemain = ttk.Combobox(form, textvariable=nama, values=PEMAIN, state="readonly")
    for kolom, (label, widget) in enumerate((
        ("Pemain", pemain),
        ("Tanggal (YYYY-MM-DD)", ttk.Entry(form, textvariable=tanggal)),
        ("Dribel (detik)", ttk.Entry(form, textvariable=detik)),
        ("Umpan tepat (0–10)", ttk.Entry(form, textvariable=umpan)),
    )):
        form.columnconfigure(kolom, weight=1)
        ttk.Label(form, text=label).grid(row=0, column=kolom, sticky="w", padx=4)
        widget.configure(width=15)
        widget.grid(row=1, column=kolom, sticky="ew", padx=4, pady=(4, 8))

    contoh = tk.BooleanVar()
    pesan = tk.StringVar()
    hasil = tk.StringVar()

    riwayat = ttk.LabelFrame(halaman, text="Riwayat pemain", padding=8)
    riwayat.pack(fill="both", expand=True, pady=10)
    kolom = ("tanggal", "dribel", "umpan")
    tabel = ttk.Treeview(riwayat, columns=kolom, show="headings", height=4)
    for kunci, label in zip(kolom, ("Tanggal", "Dribel (detik)", "Umpan tepat")):
        tabel.heading(kunci, text=label)
        tabel.column(kunci, width=140, anchor="center")
    scroll = ttk.Scrollbar(riwayat, orient="vertical", command=tabel.yview)
    tabel.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    tabel.pack(side="left", fill="both", expand=True)

    panel = ttk.LabelFrame(halaman, text="Ringkasan perkembangan", padding=10)
    panel.pack(fill="x")
    ttk.Label(panel, textvariable=hasil, justify="left").pack(anchor="w")
    ttk.Label(halaman, textvariable=pesan, wraplength=550).pack(anchor="w", pady=(6, 0))

    def tampilkan():
        sumber = CONTOH if contoh.get() else data
        sesi = sorted((sesi for sesi in sumber if sesi[0] == nama.get()),
                      key=lambda sesi: sesi[1])
        tabel.delete(*tabel.get_children())
        for _, hari, waktu, tepat in sesi:
            tabel.insert("", "end", values=(hari, f"{waktu:g}", f"{tepat}/10"))
        hasil.set(ringkasan(sesi))

    def simpan():
        try:
            nilai = validasi(tanggal.get(), detik.get(), umpan.get())
        except ValueError:
            pesan.set("Periksa tanggal, isi dribel lebih dari 0, dan masukkan umpan bulat 0–10.")
            return
        sesi = (nama.get(), *nilai)
        try:
            with FILE.open("a", newline="", encoding="utf-8") as file:
                csv.writer(file).writerow(sesi)
        except OSError:
            pesan.set("Gagal menyimpan. Pastikan folder aplikasi dapat ditulis.")
            return
        data.append(sesi)
        contoh.set(False)
        detik.set("")
        umpan.set("")
        pesan.set("Sesi tersimpan.")
        tampilkan()

    def ganti_tampilan():
        pesan.set("Mode contoh · Pilih Andi untuk melihat dua sesi." if contoh.get() else "")
        tampilkan()

    ttk.Button(form, text="Simpan sesi", command=simpan).grid(row=2, column=0, sticky="w", padx=4)
    ttk.Checkbutton(form, text="Lihat data contoh", variable=contoh,
                    command=ganti_tampilan).grid(row=2, column=1, columnspan=3, sticky="w", padx=4)
    pemain.bind("<<ComboboxSelected>>", lambda event: tampilkan())
    tampilkan()
    root.mainloop()


if __name__ == "__main__":
    utama()
