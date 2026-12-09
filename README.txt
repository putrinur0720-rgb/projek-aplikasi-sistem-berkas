APLIKASI KOMPRESI BERKAS - KRES
================================

Kebutuhan:
- Windows
- Python 3.9 atau lebih baru
- Tkinter (umumnya disertakan pada installer Python Windows)

Cara menjalankan:
1. Ekstrak ZIP project.
2. Buka folder APLIKASI_KOMPRESI_BERKAS di VS Code.
3. Buka Terminal > New Terminal.
4. (Opsional) Buat virtual environment:
   python -m venv .venv
5. Aktifkan PowerShell:
   .venv\Scripts\Activate.ps1
   Jika PowerShell memblokir aktivasi, gunakan Command Prompt:
   .venv\Scripts\activate.bat
6. Jalankan:
   python main.py

Fitur:
- Kompres satu atau beberapa file ke satu arsip .kres.
- Kompres seluruh isi folder ke satu arsip .kres.
- Dekompres arsip .kres.
- Algoritma RLE, Huffman, dan LZ77 diimplementasikan dalam file Python terpisah.
- Menampilkan ukuran asli, ukuran hasil, rasio penghematan, dan waktu kompresi.

Catatan:
- Rasio positif berarti ukuran arsip lebih kecil. Rasio negatif berarti hasil lebih besar
  karena data tidak cocok dengan algoritma atau ada overhead metadata.
- Uji dengan salinan file terlebih dahulu; jangan gunakan satu-satunya salinan data penting.
