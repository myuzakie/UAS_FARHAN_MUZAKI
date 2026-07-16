# E-Commerce Fraud Detection Ingestion Pipeline

Proyek Ujian Akhir Semester mata kuliah Communication Protocol ini membangun mock backend REST untuk menerima batch transaksi e-commerce, memvalidasi data, menyimpan transaksi valid ke clean dataset dalam memori, menyediakan quarantine dataset sintetis, dan menampilkan status pemrosesan. Seluruh data pada repositori bersifat sintetis dan hanya digunakan untuk pembelajaran.

## Identitas Mahasiswa

| Atribut | Nilai |
|---|---|
| Nama | Muhamad Farhan Muzaki |
| NIM | 25120500015 |
| Kelas | Semester 2 - Professional Class |
| Universitas | Universitas Cakrawala |
| Program Studi | Sains Data |
| Mata Kuliah | Communication Protocol |
| GitHub | [https://github.com/myuzakie/UAS_FARHAN_MUZAKI](https://github.com/myuzakie/UAS_FARHAN_MUZAKI.git) |
| YouTube Demo | [https://www.youtube.com/myuzakie](https://www.youtube.com/myuzakie) |

## Problem Statement

Sistem deteksi fraud memerlukan data transaksi yang konsisten, terstruktur, dapat diautentikasi, dan dapat ditelusuri. Proses ingestion dapat gagal karena JSON tidak lengkap, nilai transaksi tidak valid, transaksi duplikat, kredensial salah, atau gangguan komunikasi. Proyek ini menunjukkan cara kontrak REST, status HTTP, request ID, validasi, logging, serta observasi trafik membantu client dan server mengidentifikasi hasil pemrosesan secara konsisten.

## Tujuan

- Mengintegrasikan HTTP, REST, dan JSON dalam satu alur ingestion dataset.
- Menerapkan autentikasi API key pada lima endpoint bisnis.
- Memvalidasi batch dan mengubah kegagalan Pydantic menjadi HTTP 400.
- Menyediakan clean dataset, quarantine dataset, dan status job dalam memori.
- Menambahkan request ID, durasi respons, structured log, dan panduan Wireshark.
- Mendokumentasikan skenario sukses dan gagal menggunakan Postman.

## Ringkasan Arsitektur

Postman berperan sebagai client dan mengirim HTTP request berformat JSON. Middleware FastAPI membaca atau membuat `X-Request-ID`, autentikasi memeriksa `X-API-Key`, lalu Pydantic memvalidasi schema. Batch valid diterima oleh ingestion service dan transaksi unik disimpan ke clean dataset. Transaksi dengan ID yang sudah ada dimasukkan ke quarantine dataset sebagai duplikat. Status job dan statistik disimpan dalam memori. Respons JSON, response header, terminal log, dan capture Wireshark menjadi sumber observabilitas.

Sumber diagram tersedia pada [docs/architecture.mmd](docs/architecture.mmd) dan [docs/data-flow.mmd](docs/data-flow.mmd).

## Technology Stack

- Python 3.11 atau lebih baru
- FastAPI dan Pydantic
- Uvicorn ASGI server
- REST API melalui HTTP
- JSON untuk serialisasi data
- Postman untuk pengujian kontrak
- Wireshark dan Npcap untuk observasi trafik lokal
- Git dan GitHub untuk version control

## Struktur Direktori

```text
.
|-- README.md
|-- .gitignore
|-- app/
|   |-- main.py
|   |-- requirements.txt
|   |-- sample-data.json
|   `-- run.ps1
|-- docs/
|   |-- architecture.mmd
|   |-- data-flow.mmd
|   |-- laporan-uas.md
|   |-- slides-uas.md
|   |-- wireshark-guide.md
|   `-- evidence-guide.md
|-- postman/
|   `-- collection.json
`-- evidence/
    |-- README.md
    |-- success-01-valid-ingestion.txt
    |-- success-02-check-status.txt
    |-- failure-01-validation-error.txt
    |-- failure-02-unauthorized.txt
    |-- observability-log.txt
    `-- wireshark-capture.txt
```

## Prasyarat

Pastikan perintah berikut tersedia di Windows PowerShell:

```powershell
python --version
git --version
```

Versi Python minimum adalah 3.11. Postman diperlukan untuk menjalankan collection. Wireshark dan Npcap Loopback Adapter diperlukan untuk capture trafik localhost pada Windows.

## Setup Virtual Environment dan Instalasi

Jalankan dari root repositori:

```powershell
Set-Location .\app
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Alternatifnya, script berikut menyiapkan environment dan menjalankan server:

```powershell
Set-Location .\app
.\run.ps1
```

## Menjalankan FastAPI

Credential berikut hanya dummy untuk development lokal:

```powershell
Set-Location .\app
$env:API_KEY = "secret-key-123"
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Base URL API adalah `http://127.0.0.1:8000`. Dokumentasi Swagger tersedia di [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) ketika server berjalan.

## Menjalankan Postman Collection

1. Buka Postman dan pilih **Import**.
2. Pilih `postman/collection.json`.
3. Buka collection variables dan pastikan `base_url` mengarah ke `http://127.0.0.1:8000`.
4. Simpan API key pada variable `api_key`; jangan menuliskannya langsung di setiap request.
5. Jalankan **Success 1 - Valid Ingestion** agar test script menyimpan `job_id`.
6. Jalankan **Success 2 - Check Status**, request dataset, penghapusan quarantine, lalu failure scenarios.
7. Buka tab **Test Results**, response headers, dan response body untuk mengumpulkan evidence.

Restart server sebelum mengulang seluruh collection karena `QTX-9001` akan terhapus pada eksekusi pertama.

## Endpoint API

| Method | Path | Tujuan | Sukses |
|---|---|---|---|
| POST | `/api/v1/ingest` | Menerima dan memproses batch transaksi | 202 |
| GET | `/api/v1/ingest/status/{job_id}` | Mengambil status dan statistik job | 200 |
| GET | `/api/v1/datasets` | Menampilkan clean dataset | 200 |
| GET | `/api/v1/datasets/quarantine` | Menampilkan quarantine dataset | 200 |
| DELETE | `/api/v1/datasets/quarantine/{tx_id}` | Menghapus record quarantine | 200 |

Kelima endpoint memerlukan header `X-API-Key`. Client dapat mengirim `X-Request-ID`; server membuat UUID bila header tersebut tidak ada.

## Status HTTP

| Status | Makna dalam Proyek |
|---|---|
| 200 | Pengambilan status/dataset atau penghapusan berhasil |
| 202 | Batch valid diterima untuk diproses |
| 400 | Struktur JSON atau nilai field tidak valid |
| 401 | API key hilang atau salah |
| 404 | Job ID atau quarantine transaction ID tidak ditemukan |
| 500 | Error internal tak terduga tanpa stack trace pada client |

## Request ID dan Observability

Middleware menerima header opsional `X-Request-ID` dan membuat UUID jika client tidak mengirimkannya. Nilai tersebut muncul pada response body dan header `X-Request-ID`. Header `X-Process-Time-Ms` menunjukkan durasi pemrosesan dalam milidetik. Setiap request menghasilkan structured terminal log berisi timestamp, request ID, method, path, status, dan durasi. Nilai request ID yang sama dapat dicocokkan antara Postman dan terminal.

## Wireshark

Gunakan Npcap Loopback Adapter pada Windows, mulai capture, lalu kirim request Postman saat server berjalan. Display filter yang direkomendasikan:

```text
http
tcp.port == 8000
http.request
http.response
```

Capture harus menunjukkan alamat sumber/tujuan, port TCP 8000, method, path, dan status respons bila dissector HTTP dapat membaca paket. Detail lengkap dan batasannya dijelaskan pada [docs/wireshark-guide.md](docs/wireshark-guide.md).

## Checklist Evidence

| File | Isi Screenshot Nyata |
|---|---|
| `evidence/success-01.png` | Valid ingestion dengan status 202 |
| `evidence/success-02.png` | Check status dengan status 200 |
| `evidence/failure-01.png` | Amount negatif dengan status 400 |
| `evidence/failure-02.png` | API key tidak dikirim dengan status 401 |
| `evidence/observability-log.png` | Terminal log yang menampilkan request ID dan durasi |
| `evidence/wireshark-capture.png` | Trafik Wireshark dengan filter port 8000 |

File `.txt` pada folder `evidence/` adalah petunjuk pengambilan screenshot, bukan bukti bahwa pengujian sudah dilakukan. Lihat [docs/evidence-guide.md](docs/evidence-guide.md).

## Git dan GitHub

Generator sudah menginisialisasi repository lokal dan mengatur remote `origin`. Verifikasi sebelum push:

```powershell
git status
git remote -v
git log --oneline -n 3
git push -u origin main
```

Jika remote telah memiliki commit, jangan menggunakan force push. Periksa history terlebih dahulu:

```powershell
git fetch origin
git log --oneline --graph --decorate --all
git pull --rebase origin main
git push -u origin main
```

Repository target: [https://github.com/myuzakie/UAS_FARHAN_MUZAKI](https://github.com/myuzakie/UAS_FARHAN_MUZAKI.git)

## Peringatan Keamanan

`secret-key-123` adalah credential dummy untuk development lokal. Credential produksi tidak boleh dimasukkan ke source code, commit Git, screenshot, atau video. Gunakan environment variable pada server dan variable bertipe secret pada Postman. Sembunyikan atau blur nilai `X-API-Key` dalam seluruh evidence. HTTP localhost tidak menyediakan TLS sehingga payload dapat terbaca apabila capture berhasil.

## Known Limitations

- Semua data berada di memori dan hilang ketika server restart.
- Job diselesaikan secara sinkron sebagai simulasi; tidak ada worker asynchronous.
- Tidak ada database, TLS, rate limiter, persistent audit trail, atau distributed tracing.
- API key sederhana tidak cocok untuk production.
- Retry POST dengan `tx_id` yang sama akan diklasifikasikan sebagai duplikat, tetapi belum memakai idempotency key formal.
- Capture loopback bergantung pada konfigurasi Npcap dan sistem operasi.

## Future Improvements

Pengembangan berikutnya dapat menggunakan PostgreSQL, Redis atau message queue, background worker, HTTPS/TLS, OAuth2 atau JWT, idempotency key, rate limiting, retry dengan exponential backoff, Prometheus, centralized structured logs, OpenTelemetry, Docker, dan automated tests pada CI/CD.

## Laporan dan Presentasi

- Draft laporan: [docs/laporan-uas.md](docs/laporan-uas.md)
- Draft slide: [docs/slides-uas.md](docs/slides-uas.md)
- Video demo: [https://www.youtube.com/myuzakie](https://www.youtube.com/myuzakie)

Status GitHub push, video, screenshot, dan Wireshark harus ditulis sesuai hasil aktual. Dokumentasi ini tidak menyatakan bahwa evidence manual tersebut telah selesai dikumpulkan.
