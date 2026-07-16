# Panduan Observasi Trafik dengan Wireshark

Panduan ini membantu mahasiswa membuat evidence nyata. Proyek dan generator tidak melakukan capture secara otomatis.

## 1. Menjalankan Server

Buka Windows PowerShell pada root project, lalu jalankan:

```powershell
Set-Location .\app
.\.venv\Scripts\Activate.ps1
$env:API_KEY = "secret-key-123"
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Biarkan terminal tetap terbuka agar structured log dapat terlihat.

## 2. Memilih Adapter Loopback

Trafik `127.0.0.1` tidak melewati adapter Wi-Fi atau Ethernet biasa. Pada Windows, install Wireshark bersama Npcap dan aktifkan dukungan loopback. Pilih **Npcap Loopback Adapter** atau adapter dengan nama serupa. Jika adapter tidak tersedia, jalankan installer Npcap kembali dan pastikan komponen loopback terpasang.

## 3. Memulai Capture

1. Buka Wireshark sebagai user yang memiliki izin capture.
2. Pilih Npcap Loopback Adapter.
3. Klik **Start Capturing Packets**.
4. Kirim request dari Postman ke `http://127.0.0.1:8000`.
5. Hentikan capture setelah respons diterima.

## 4. Display Filter

Gunakan satu filter berikut sesuai informasi yang ingin diamati:

```text
http
tcp.port == 8000
http.request
http.response
```

Filter `tcp.port == 8000` biasanya paling aman karena tetap menampilkan paket walaupun Wireshark belum mengenali protokol sebagai HTTP. Jika paket hanya terdeteksi sebagai TCP, gunakan **Analyze > Decode As**, pilih port 8000, lalu pilih HTTP.

## 5. Evidence yang Harus Terlihat

Screenshot `evidence/wireshark-capture.png` sebaiknya memperlihatkan:

- source dan destination loopback;
- TCP source/destination port, termasuk port 8000;
- HTTP method seperti POST atau GET;
- request path seperti `/api/v1/ingest`;
- response status seperti `202 Accepted`, `400 Bad Request`, atau `401 Unauthorized`;
- display filter yang sedang digunakan.

Atur kolom dan panel detail agar informasi penting terbaca tanpa menampilkan credential.

## 6. Keterbatasan Payload

Payload tidak selalu langsung terlihat karena segmentasi TCP, pengaturan dissector, izin capture, offloading, atau pemilihan adapter yang salah. Jika payload tidak terlihat tetapi handshake dan paket port 8000 terlihat, dokumentasikan kondisi aktual tersebut secara jujur. Jangan menyatakan body JSON berhasil ditangkap jika panel packet bytes tidak menunjukkannya.

## 7. HTTP dan HTTPS/TLS

Proyek lokal ini menggunakan HTTP sehingga header dan payload berpotensi terbaca pada capture yang berhasil. Pada HTTPS, TLS mengenkripsi application payload; Wireshark biasanya hanya menampilkan metadata koneksi kecuali memiliki session keys yang sah. Encryption tersebut merupakan perlindungan yang wajib dipakai pada deployment produksi.

## 8. Troubleshooting

- Pastikan Postman memakai `127.0.0.1`, bukan host remote.
- Pastikan server benar-benar listen pada port 8000.
- Uji dengan `tcp.port == 8000` sebelum memakai filter `http`.
- Restart Wireshark setelah instalasi Npcap.
- Jika capture tetap tidak tersedia, tulis adapter, filter, waktu pengujian, dan pesan error pada laporan sebagai limitation.

## 9. Keamanan Evidence

Jangan capture data pribadi atau credential nyata. Nilai API key proyek adalah dummy, tetapi tetap sembunyikan atau blur header `X-API-Key` agar evidence mengikuti praktik keamanan yang benar. Capture hanya trafik sintetis milik proyek ini.
