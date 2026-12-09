import os
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import archive

class CompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KRES - Aplikasi Kompresi Berkas")
        self.root.geometry("850x620")
        self.root.minsize(720, 540)
        self.files = []
        self.folder = None
        self._style()
        self._build()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("TButton", padding=7)

    def _build(self):
        outer = ttk.Frame(self.root, padding=20)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="KRES — Kompresi Berkas", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Kompres dan dekompres file menggunakan algoritma RLE, Huffman, dan LZ77.",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 18))

        algo_frame = ttk.LabelFrame(outer, text="Pengaturan kompresi", padding=12)
        algo_frame.pack(fill="x")
        ttk.Label(algo_frame, text="Pilih algoritma:").grid(row=0, column=0, sticky="w")
        self.algorithm = tk.StringVar(value="RLE")
        ttk.Combobox(algo_frame, textvariable=self.algorithm, values=["RLE", "Huffman", "LZ77"],
                     state="readonly", width=18).grid(row=0, column=1, padx=10, sticky="w")

        source = ttk.LabelFrame(outer, text="Sumber berkas", padding=12)
        source.pack(fill="x", pady=12)
        ttk.Button(source, text="Pilih file", command=self.pick_files).grid(row=0, column=0, padx=(0,8))
        ttk.Button(source, text="Pilih folder", command=self.pick_folder).grid(row=0, column=1)
        self.source_label = ttk.Label(source, text="Belum ada file/folder dipilih.")
        self.source_label.grid(row=1, column=0, columnspan=3, sticky="w", pady=(10,0))

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(0,12))
        ttk.Button(actions, text="Kompres → .kres", style="Accent.TButton",
                   command=self.compress).pack(side="left", padx=(0,8))
        ttk.Button(actions, text="Dekompres .kres", command=self.decompress).pack(side="left")

        result = ttk.LabelFrame(outer, text="Hasil proses", padding=12)
        result.pack(fill="both", expand=True)
        self.result = tk.Text(result, height=12, wrap="word", font=("Consolas", 10),
                              relief="flat", background="#f4f6f8")
        self.result.pack(fill="both", expand=True)
        self.result.insert("end", "Selamat datang! Pilih file atau folder, lalu klik Kompres.\n")
        self.result.configure(state="disabled")
        ttk.Label(outer, text="Format arsip aplikasi: .kres  |  Dekompresi mengembalikan isi file.",
                  style="Sub.TLabel").pack(anchor="w", pady=(10,0))

    def log(self, text):
        self.result.configure(state="normal")
        self.result.insert("end", text + "\n")
        self.result.see("end")
        self.result.configure(state="disabled")

    def pick_files(self):
        paths = filedialog.askopenfilenames(title="Pilih satu atau beberapa file")
        if paths:
            self.files = list(paths)
            self.folder = None
            self.source_label.config(text=f"{len(self.files)} file dipilih: " +
                                     ", ".join(Path(p).name for p in self.files[:3]))
            self.log(f"File dipilih: {len(self.files)}")

    def pick_folder(self):
        folder = filedialog.askdirectory(title="Pilih folder yang akan dikompres")
        if folder:
            self.folder = folder
            self.files = []
            self.source_label.config(text=f"Folder dipilih: {folder}")
            self.log(f"Folder dipilih: {folder}")

    def compress(self):
        if not self.files and not self.folder:
            messagebox.showwarning("Belum ada sumber", "Pilih file atau folder terlebih dahulu.")
            return
        output = filedialog.asksaveasfilename(
            title="Simpan hasil kompresi", defaultextension=".kres",
            filetypes=[("KRES archive", "*.kres")], initialfile="hasil_kompresi.kres")
        if not output:
            return
        try:
            start = time.perf_counter()
            algo = self.algorithm.get()
            if self.folder:
                archive.compress_folder(self.folder, output, algo)
                count = sum(1 for p in Path(self.folder).rglob("*") if p.is_file())
            else:
                archive.compress_files(self.files, output, algo)
                count = len(self.files)
            elapsed = time.perf_counter() - start
            original_total = sum(e.stat().st_size for e in
                                 ([Path(self.folder)] if False else
                                  ([p for p in Path(self.folder).rglob("*") if p.is_file()] if self.folder
                                   else [Path(p) for p in self.files])))
            compressed_size = Path(output).stat().st_size
            ratio = ((original_total - compressed_size) / original_total * 100) if original_total else 0
            self.log("\n=== KOMPRESI BERHASIL ===")
            self.log(f"Algoritma       : {algo}")
            self.log(f"Jumlah file     : {count}")
            self.log(f"Ukuran asli     : {original_total:,} byte")
            self.log(f"Ukuran hasil    : {compressed_size:,} byte")
            self.log(f"Rasio penghematan: {ratio:.2f}%")
            self.log(f"Waktu kompresi  : {elapsed:.6f} detik")
            self.log(f"Disimpan di     : {output}")
            messagebox.showinfo("Berhasil", "Kompresi selesai!\n\n" + output)
        except Exception as exc:
            messagebox.showerror("Gagal mengompres", str(exc))
            self.log(f"ERROR: {exc}")

    def decompress(self):
        source = filedialog.askopenfilename(title="Pilih arsip .kres",
                                            filetypes=[("KRES archive", "*.kres"), ("Semua file", "*.*")])
        if not source:
            return
        destination = filedialog.askdirectory(title="Pilih folder tujuan dekompresi")
        if not destination:
            return
        try:
            header, written = archive.decompress_archive(source, destination)
            self.log("\n=== DEKOMPRESI BERHASIL ===")
            self.log(f"Algoritma : {header['algorithm']}")
            self.log(f"Jenis arsip: {header['mode']}")
            self.log(f"File dipulihkan: {len(written)}")
            self.log(f"Lokasi hasil: {destination}")
            messagebox.showinfo("Berhasil", f"Dekompresi selesai!\n{len(written)} file dipulihkan.")
        except Exception as exc:
            messagebox.showerror("Gagal dekompresi", str(exc))
            self.log(f"ERROR: {exc}")

def main():
    root = tk.Tk()
    CompressorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
