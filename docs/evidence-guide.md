# Evidence Guide

Screenshot harus dibuat oleh mahasiswa setelah aplikasi benar-benar dijalankan. File `.txt` pada folder `evidence/` hanya menjelaskan target screenshot dan tidak boleh dianggap sebagai bukti eksekusi.

| Evidence | Required Screenshot |
|---|---|
| `success-01.png` | Valid ingestion response with 202 |
| `success-02.png` | Check status response with 200 |
| `failure-01.png` | Negative amount response with 400 |
| `failure-02.png` | Missing API key response with 401 |
| `observability-log.png` | Uvicorn terminal logs showing request ID and duration |
| `wireshark-capture.png` | Wireshark traffic filtered by port 8000 |

## Prosedur Pengambilan

1. Jalankan server FastAPI dari folder `app`.
2. Import `postman/collection.json`.
3. Jalankan request sesuai urutan collection.
4. Pastikan screenshot Postman memperlihatkan nama request, URL, status, body, test result, dan header observability yang relevan.
5. Sembunyikan atau blur nilai `X-API-Key`.
6. Ambil terminal log dengan request ID yang dapat dicocokkan ke respons Postman.
7. Lakukan capture Wireshark secara manual menggunakan panduan terpisah.
8. Simpan screenshot dengan nama file persis seperti tabel.
9. Isi kolom actual status dan result pada `docs/laporan-uas.md` berdasarkan hasil nyata.

## Kriteria Kejujuran Evidence

Jangan membuat atau mengedit screenshot agar tampak seolah pengujian berhasil. Jika hasil aktual berbeda dari expected result, simpan evidence apa adanya, jelaskan penyebab, lakukan perbaikan, lalu ulangi pengujian. GitHub push, upload YouTube, dan capture Wireshark hanya boleh ditandai selesai setelah diverifikasi langsung.
