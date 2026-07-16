# HALAMAN 1 - COVER

<div align="center">

## UNIVERSITAS CAKRAWALA

### FAKULTAS KOMPUTER

### PROGRAM STUDI SAINS DATA

<br>

## LAPORAN UJIAN AKHIR SEMESTER

### MATA KULIAH COMMUNICATION PROTOCOL

<br>

# E-COMMERCE FRAUD DETECTION INGESTION PIPELINE

<br>

| Identitas | Keterangan |
|---|---|
| Nama | Muhamad Farhan Muzaki |
| NIM | 25120500015 |
| Kelas | Semester 2 - Professional |
| Dosen | Haikal Shiddiq, S.Kom., M.T. |

<br>

**GitHub:** [https://github.com/myuzakie/UAS_FARHAN_MUZAKI](https://github.com/myuzakie/UAS_FARHAN_MUZAKI.git)

**YouTube:** [https://www.youtube.com/myuzakie](https://www.youtube.com/myuzakie)

<br>

**TAHUN AKADEMIK 2025/2026**

</div>

> Catatan verifikasi: tautan GitHub dan YouTube dicantumkan sebagai target publikasi. Status push repository, upload video, dan kelengkapan evidence harus diperiksa mahasiswa sebelum laporan dikonversi menjadi PDF.

<div style="page-break-after: always;"></div>

# HALAMAN 2 - PROBLEM STATEMENT

## 2.1 Latar Belakang

Sistem deteksi kecurangan pada e-commerce bergantung pada aliran data transaksi yang konsisten, terstruktur, aman, dan dapat ditelusuri. Model analitik tidak dapat menghasilkan keputusan yang andal apabila data sumber rusak, field penting tidak tersedia, atau nilai transaksi tidak masuk akal. Sebelum data dipakai untuk feature engineering maupun scoring fraud, sebuah ingestion layer perlu memastikan bahwa format setiap transaksi sesuai kontrak yang disepakati.

Komunikasi antara sistem checkout dan ingestion service juga dapat gagal. Penyebab yang umum antara lain malformed JSON, nilai `amount` negatif, field wajib yang hilang, transaksi dengan identifier duplikat, API key yang salah, timeout, dan gangguan koneksi. Karena itu, client membutuhkan response yang tidak ambigu melalui status HTTP, body JSON standar, dan identifier yang dapat dikorelasikan dengan log server.

## 2.2 Rumusan Masalah

Mini project ini membahas tiga pertanyaan utama:

1. Bagaimana client mengirim batch transaksi melalui protokol yang mudah diuji dan terdokumentasi?
2. Bagaimana service membedakan request valid, validation error, authentication error, dan resource yang tidak ditemukan?
3. Bagaimana request dapat ditelusuri dari Postman ke terminal log dan trafik jaringan lokal?

## 2.3 Alasan Memilih API Ingestion Dataset

Use case API ingestion dipilih karena menghubungkan konsep protocol communication dengan kebutuhan data science. Data transaksi datang dari sistem operasional, melewati network interface, divalidasi, lalu masuk ke dataset yang siap digunakan. REST dan JSON membuat kontrak tersebut mudah diamati menggunakan Postman, Swagger, terminal log, dan Wireshark.

Use case ini realistis untuk pembelajaran karena fraud detection memerlukan data berkecepatan tinggi dan kualitas data yang terukur. Walaupun implementasi proyek menggunakan mock data, pola request, validasi, quarantine, job status, dan observability serupa dengan komponen awal pada data platform produksi.

## 2.4 Tujuan Proyek

- Membangun lima endpoint REST dengan FastAPI.
- Mengimplementasikan API key authentication dan standar status HTTP.
- Mengubah validation error menjadi kontrak HTTP 400 yang konsisten.
- Menyimpan transaksi valid, record quarantine, dan statistik job dalam memori.
- Menyediakan request ID, process time, structured log, dan panduan capture trafik.
- Menyiapkan collection Postman untuk skenario sukses dan gagal.

## 2.5 Ruang Lingkup dan Pengecualian

Ruang lingkup mencakup komunikasi HTTP localhost, JSON serialization, schema validation, in-memory storage, mock job processing, Postman testing, serta dokumentasi evidence. Seluruh identitas transaksi merupakan data sintetis.

Proyek tidak mencakup model machine learning fraud detection, database persisten, worker asynchronous nyata, deployment cloud, TLS, authentication production, dashboard, atau integrasi ke payment gateway. Pengecualian tersebut menjaga fokus UAS pada communication protocol dan desain API.

<div style="page-break-after: always;"></div>

# HALAMAN 3 - ARCHITECTURE AND DATA FLOW

## 3.1 Architecture Canvas

Arsitektur dibagi menjadi client, protocol, middleware, security, validation, service, storage, observability, dan evidence.

| Komponen | Peran |
|---|---|
| E-Commerce Client / Postman | Membentuk request, header, dan JSON body serta memeriksa response |
| HTTP REST + JSON | Menjadi mekanisme request-response dan serialisasi lintas komponen |
| Request Middleware | Membaca atau membuat `X-Request-ID` dan mengukur process time |
| API Key Authentication | Menolak request tanpa credential development yang benar |
| Validation Layer | Memastikan batch dan transaksi sesuai Pydantic schema |
| FastAPI Ingestion Service | Membuat job ID dan mengatur pemrosesan data |
| In-Memory Job Store | Menyimpan status dan statistik job selama proses server hidup |
| Clean Dataset Store | Menyimpan transaksi valid dan unik |
| Quarantine Dataset Store | Menyimpan mock invalid records serta transaksi duplikat |
| Structured Terminal Logs | Menyediakan timestamp, request ID, method, path, status, dan durasi |
| Wireshark Traffic Capture | Mengamati komunikasi HTTP lokal pada TCP port 8000 |
| GitHub Repository / Evidence | Menyimpan source code, dokumentasi, dan screenshot nyata |

## 3.2 Diagram Arsitektur

[INSERT ARCHITECTURE DIAGRAM HERE]

Source: `docs/architecture.mmd`

## 3.3 Diagram Aliran Data

[INSERT DATA FLOW DIAGRAM HERE]

Source: `docs/data-flow.mmd`

## 3.4 Urutan Aliran

1. Client mengirim batch transaksi JSON.
2. HTTP request mencapai FastAPI pada port 8000.
3. Middleware membaca `X-Request-ID` atau membuat UUID.
4. Dependency authentication memvalidasi `X-API-Key`.
5. Pydantic memvalidasi batch dan seluruh transaksi.
6. Request tidak valid dikembalikan sebagai HTTP 400.
7. Request tanpa API key yang benar dikembalikan sebagai HTTP 401.
8. Batch valid memperoleh job ID unik.
9. Transaksi unik masuk ke clean dataset; identifier yang sudah ada dikarantina sebagai duplikat.
10. Statistik job disimpan di job store.
11. Client dapat memanggil endpoint status menggunakan job ID.
12. Response headers dan terminal log menyediakan observability.
13. Wireshark dapat mengamati trafik HTTP lokal sesuai dukungan adapter loopback.

## 3.5 Ekspor Mermaid

Buka [Mermaid Live Editor](https://mermaid.live), tempel isi file `.mmd`, lalu pilih **Actions > Export PNG**. Simpan hasil arsitektur sebagai `architecture.png` dan aliran data sebagai `data-flow.png`. Masukkan kedua gambar tersebut pada marker laporan di atas. Alternatifnya, gunakan Mermaid CLI apabila sudah terpasang:

```powershell
mmdc -i .\docs\architecture.mmd -o .\docs\architecture.png
mmdc -i .\docs\data-flow.mmd -o .\docs\data-flow.png
```

<div style="page-break-after: always;"></div>

# HALAMAN 4 - PROTOCOL SELECTION

## 4.1 REST, HTTP, dan JSON

REST dipakai sebagai architectural style karena resource dan operasi dapat dipetakan ke URL serta HTTP method yang standar. Client mengirim request dan server mengembalikan satu response untuk setiap interaksi. `POST` digunakan untuk membuat ingestion job, `GET` untuk membaca status atau dataset, dan `DELETE` untuk menghapus record quarantine.

JSON dipilih sebagai format serialisasi karena mudah dibaca manusia, didukung langsung oleh Postman dan FastAPI, serta dapat merepresentasikan object, array, number, string, boolean, dan null. Pydantic mengubah JSON request menjadi typed model dan menolak struktur yang tidak sesuai kontrak.

Komunikasi bersifat stateless pada level protokol: setiap request bisnis membawa API key sendiri dan tidak bergantung pada HTTP session. Service tetap memiliki application state sementara berupa job dan dataset dalam memori. Perbedaan ini penting karena stateless communication tidak berarti server dilarang menyimpan domain data.

## 4.2 Standard Status Codes

Status `202 Accepted` menyatakan batch valid sudah diterima, sedangkan status job diperiksa melalui resource terpisah. Status `200 OK` digunakan untuk read dan delete yang berhasil. Client error dibedakan menjadi `400 Bad Request`, `401 Unauthorized`, dan `404 Not Found`. Error internal yang tidak terduga menggunakan `500 Internal Server Error` tanpa membocorkan stack trace.

## 4.3 Alasan REST Sesuai

Batch ingestion tidak memerlukan koneksi dua arah yang terus terbuka. Client dapat mengirim satu batch, menerima job ID, lalu melakukan polling status. Pola ini sederhana, mudah diuji, kompatibel dengan banyak platform, dan cukup untuk volume mock pada proyek pendidikan.

## 4.4 Perbandingan Alternatif

| Teknologi | Alasan Tidak Dipilih untuk Mini Project |
|---|---|
| WebSocket | Cocok untuk komunikasi dua arah real-time, tetapi ingestion batch tidak membutuhkan koneksi persisten atau server push |
| MQTT | Efisien untuk pub/sub dan perangkat IoT, tetapi memerlukan broker serta menambah komponen yang tidak dibutuhkan oleh use case HTTP API |
| gRPC | Menawarkan kontrak Protocol Buffers dan performa tinggi, tetapi tooling browser/Postman dan pembelajaran inspeksi JSON menjadi lebih kompleks |

Alternatif tersebut bukan teknologi yang buruk. Keputusan didasarkan pada ukuran, tujuan akademik, kebutuhan interoperability, dan kemudahan observasi proyek ini.

## 4.5 Keterbatasan dan Keamanan Protokol

Server berjalan melalui HTTP localhost tanpa TLS. Header dan payload tidak terenkripsi dan berpotensi terlihat dalam packet capture. Konfigurasi ini hanya dapat digunakan untuk development lokal. Deployment nyata harus memakai HTTPS agar TLS melindungi data in transit.

API key tunggal juga memiliki keterbatasan: tidak ada user identity, expiration, scope, rotation otomatis, atau revocation per client. Nilai default hanyalah dummy credential. Sistem produksi sebaiknya memakai OAuth2 atau JWT dan secret management.

Wireshark pada localhost bergantung pada Npcap Loopback Adapter. Payload mungkin tidak terlihat karena adapter, TCP segmentation, atau dissector. Evidence harus menyatakan kondisi aktual dan tidak boleh mengklaim capture yang tidak terjadi.

<div style="page-break-after: always;"></div>

# HALAMAN 5 - ENDPOINT DESIGN

## 5.1 Tabel Endpoint

| No. | Method | Path | Purpose | Required Headers | Request Body | Success Response | Error Response | Expected Status |
|---:|---|---|---|---|---|---|---|---|
| 1 | POST | `/api/v1/ingest` | Submit batch dan membuat job | `Content-Type: application/json`, `X-API-Key`, optional `X-Request-ID` | `TransactionBatch` | job ID, batch ID, accepted status, request ID | 400 validation, 401 auth, 500 internal | 202 |
| 2 | GET | `/api/v1/ingest/status/{job_id}` | Mengambil status dan statistik job | `X-API-Key`, optional `X-Request-ID` | Tidak ada | job metadata dan processing statistics | 401 auth, 404 job, 500 internal | 200 |
| 3 | GET | `/api/v1/datasets` | Mengambil clean dataset | `X-API-Key`, optional `X-Request-ID` | Tidak ada | total record dan array transaksi valid | 401 auth, 500 internal | 200 |
| 4 | GET | `/api/v1/datasets/quarantine` | Mengambil quarantine dataset | `X-API-Key`, optional `X-Request-ID` | Tidak ada | total record, reason, dan raw record | 401 auth, 500 internal | 200 |
| 5 | DELETE | `/api/v1/datasets/quarantine/{tx_id}` | Menghapus satu quarantine record | `X-API-Key`, optional `X-Request-ID` | Tidak ada | transaction ID dan pesan deletion | 401 auth, 404 record, 500 internal | 200 |

## 5.2 Contoh Valid Ingestion Request

```json
{
  "source": "ecommerce-checkout",
  "batch_id": "BATCH-2026-001",
  "transactions": [
    {
      "tx_id": "TX-10001",
      "user_id": "USR-901",
      "merchant_id": "MRC-100",
      "amount": 275000.0,
      "currency": "IDR",
      "transaction_time": "2026-07-09T09:30:00Z",
      "device_id": "DEVICE-001",
      "ip_address": "192.0.2.10"
    }
  ]
}
```

## 5.3 Contoh HTTP 202 Response

Nilai ID berikut adalah contoh format dokumentasi, bukan evidence eksekusi.

```json
{
  "success": true,
  "request_id": "POSTMAN-SUCCESS-INGEST-001",
  "job_id": "JOB-A1B2C3D4E5F6",
  "batch_id": "BATCH-2026-001",
  "status": "accepted",
  "message": "Transaction batch accepted for processing"
}
```

## 5.4 Contoh HTTP 400 Response

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "request_id": "POSTMAN-FAILURE-VALIDATION-001",
    "details": [
      {
        "location": ["body", "transactions", "0", "amount"],
        "message": "Input should be greater than or equal to 0",
        "type": "greater_than_equal"
      }
    ]
  }
}
```

## 5.5 Contoh HTTP 401 Response

```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Missing or invalid API key",
    "request_id": "POSTMAN-FAILURE-AUTH-001"
  }
}
```

## 5.6 Standard Error Contract

Semua error memiliki `success=false` dan object `error`. Field `code` merupakan machine-readable category, `message` memberi penjelasan aman untuk client, dan `request_id` digunakan untuk korelasi. Validation error menambahkan `details` agar lokasi field yang bermasalah dapat diperbaiki. Internal error tidak mengirim stack trace atau informasi filesystem kepada client.

<div style="page-break-after: always;"></div>

# HALAMAN 6 - SUCCESS EVIDENCE

## 6.1 Success Scenario 1: Valid Ingestion

Client mengirim `POST /api/v1/ingest` dengan API key yang benar dan batch berisi tiga transaksi sintetis valid. FastAPI memvalidasi seluruh field, membuat job ID unik, menyimpan transaksi yang belum pernah diterima, dan mengembalikan HTTP 202. Response body harus memuat `success=true`, `job_id`, `batch_id`, `status=accepted`, serta `request_id`. Response headers harus memuat `X-Request-ID` dan `X-Process-Time-Ms`.

Expected result:

- Method: POST
- Authentication: API key valid
- Payload: tiga transaksi valid
- HTTP status: 202 Accepted
- Job ID: dibuat oleh server dan disimpan ke Postman collection variable
- Request ID: dikembalikan pada body dan header

[INSERT SCREENSHOT: evidence/success-01.png HERE]

Hasil aktual: **[ISI SETELAH PENGUJIAN]**

Analisis evidence: **[JELASKAN STATUS, JOB ID, REQUEST ID, HEADER, DAN POSTMAN TEST RESULT]**

## 6.2 Success Scenario 2: Check Status

Client menggunakan `job_id` dari skenario pertama untuk memanggil `GET /api/v1/ingest/status/{job_id}`. Job yang tersedia harus menghasilkan HTTP 200 dengan `status=completed` dan statistics berisi `received`, `valid`, `quarantined`, serta `duplicates`. Untuk eksekusi pertama pada server baru, tiga transaction ID unik seharusnya menghasilkan `received=3` dan `valid=3`.

Expected result:

- Method: GET
- Job ID: existing job dari valid ingestion
- HTTP status: 200 OK
- Statistics: tersedia dan received lebih besar dari nol
- Trace headers: tersedia

[INSERT SCREENSHOT: evidence/success-02.png HERE]

Hasil aktual: **[ISI SETELAH PENGUJIAN]**

Analisis evidence: **[COCOKKAN JOB ID DAN STATISTIK DENGAN REQUEST INGESTION]**

<div style="page-break-after: always;"></div>

# HALAMAN 7 - FAILURE EVIDENCE

## 7.1 Failure Scenario 1: Negative Amount

Request mengirim transaksi dengan `amount=-50000`. Constraint `ge=0` pada model Pydantic menolak nilai tersebut. Custom exception handler mengubah default FastAPI 422 menjadi HTTP 400 dan membentuk error contract dengan code `VALIDATION_ERROR`. Response tidak boleh memuat Python stack trace.

Expected result:

- Method: POST
- API key: valid
- Invalid field: negative amount
- HTTP status: 400 Bad Request
- Error code: `VALIDATION_ERROR`
- Stack trace: tidak terekspos

[INSERT SCREENSHOT: evidence/failure-01.png HERE]

Hasil aktual: **[ISI SETELAH PENGUJIAN]**

Analisis evidence: **[JELASKAN DETAIL VALIDASI DAN KONTRAK ERROR]**

## 7.2 Failure Scenario 2: Missing API Key

Request sengaja tidak mengirim header `X-API-Key`. Dependency authentication membandingkan header dengan environment variable `API_KEY` dan menolak request sebelum business processing. Response menggunakan HTTP 401 dengan code `UNAUTHORIZED` dan request ID untuk penelusuran.

Expected result:

- Method: POST
- API key: tidak dikirim
- HTTP status: 401 Unauthorized
- Error code: `UNAUTHORIZED`
- Business processing: tidak dijalankan

[INSERT SCREENSHOT: evidence/failure-02.png HERE]

Hasil aktual: **[ISI SETELAH PENGUJIAN]**

Analisis evidence: **[JELASKAN BAHWA REQUEST DITOLAK OLEH AUTHENTICATION LAYER]**

## 7.3 Optional Reliability Tests

Collection juga menyediakan `Check Unknown Job ID` dan `Delete Unknown Quarantine Record`. Keduanya diharapkan menghasilkan HTTP 404 dengan error code yang spesifik dan request ID. Request `Invalid API Key` menguji perbedaan antara credential yang hilang dan credential yang salah; keduanya harus menghasilkan HTTP 401 tanpa membocorkan nilai credential yang diharapkan.

Hasil optional tests: **[ISI SETELAH PENGUJIAN]**

<div style="page-break-after: always;"></div>

# HALAMAN 8 - OBSERVABILITY AND TRAFFIC EVIDENCE

## 8.1 Structured Logging

Uvicorn menjalankan aplikasi ASGI dan menampilkan access information pada terminal. Middleware proyek menambahkan satu structured log untuk setiap request. Log memuat timestamp ISO 8601, request ID, HTTP method, path, status code, dan durasi dalam millisecond. Format key-value membantu pencarian serta parsing oleh log management system pada pengembangan berikutnya.

Contoh format dokumentasi:

```text
INFO timestamp=2026-07-09T09:30:00+00:00 request_id=POSTMAN-SUCCESS-INGEST-001 method=POST path=/api/v1/ingest status=202 duration_ms=4.31
```

Baris tersebut hanya contoh format. Evidence aktual harus berasal dari terminal saat pengujian.

## 8.2 Request Correlation dan Timing

Client dapat menyediakan `X-Request-ID`. Jika tidak tersedia, server membuat UUID. Nilai yang sama dikembalikan melalui response header dan body, sehingga mahasiswa dapat mencocokkan satu Postman response dengan satu terminal log. `X-Process-Time-Ms` mengukur waktu yang digunakan aplikasi, bukan keseluruhan network round-trip time. Postman response time dapat lebih besar karena mencakup overhead client dan komunikasi.

[INSERT SCREENSHOT: evidence/observability-log.png HERE]

Hasil observability: **[ISI SETELAH PENGUJIAN]**

## 8.3 Wireshark Traffic Observation

Wireshark digunakan untuk mengamati request dan response pada TCP port 8000. Pada Windows, localhost umumnya memerlukan Npcap Loopback Adapter. Filter `tcp.port == 8000` menampilkan seluruh paket pada port proyek, sedangkan `http.request` atau `http.response` dapat dipakai ketika dissector mengenali HTTP.

Evidence ideal memperlihatkan source, destination, port, method, path, dan response status. Capture harus dilakukan pada saat Postman mengirim request. Proyek tidak mengklaim capture otomatis.

[INSERT SCREENSHOT: evidence/wireshark-capture.png HERE]

Hasil traffic observation: **[ISI SETELAH PENGUJIAN]**

## 8.4 Keterbatasan dan Keamanan

Capture loopback dapat terbatas karena adapter, permission, segmentation, atau protocol decoding. Jika hanya paket TCP yang terlihat, laporan harus menyatakan kondisi tersebut. Pada HTTP lokal, payload tidak memiliki encryption. Pada HTTPS, TLS menyembunyikan application payload dari capture biasa. Screenshot dan video tidak boleh menampilkan credential nyata; bahkan API key dummy sebaiknya disembunyikan untuk menunjukkan praktik keamanan yang benar.

<div style="page-break-after: always;"></div>

# HALAMAN 9 - TESTING RESULT AND RELIABILITY

## 9.1 Tabel Hasil Pengujian

| Test ID | Scenario | Endpoint | Expected Status | Actual Status | Result | Evidence Filename |
|---|---|---|---:|---|---|---|
| TC-S01 | Valid ingestion | `POST /api/v1/ingest` | 202 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | `success-01.png` |
| TC-S02 | Check existing job | `GET /api/v1/ingest/status/{job_id}` | 200 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | `success-02.png` |
| TC-S03 | List clean dataset | `GET /api/v1/datasets` | 200 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |
| TC-S04 | List quarantine dataset | `GET /api/v1/datasets/quarantine` | 200 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |
| TC-S05 | Delete existing quarantine | `DELETE /api/v1/datasets/quarantine/{tx_id}` | 200 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |
| TC-F01 | Negative amount | `POST /api/v1/ingest` | 400 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | `failure-01.png` |
| TC-F02 | Missing API key | `POST /api/v1/ingest` | 401 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | `failure-02.png` |
| TC-F03 | Unknown job ID | `GET /api/v1/ingest/status/JOB-DOES-NOT-EXIST` | 404 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |
| TC-F04 | Unknown quarantine ID | `DELETE /api/v1/datasets/quarantine/QTX-DOES-NOT-EXIST` | 404 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |
| TC-F05 | Invalid API key | `GET /api/v1/datasets` | 401 | [ISI SETELAH PENGUJIAN] | [PASS/FAIL] | [OPSIONAL] |

Tabel tidak menyatakan seluruh test telah lulus. Kolom actual status dan result wajib diisi berdasarkan Postman Test Results serta evidence aktual.

## 9.2 Analisis Status Code

Valid ingestion menggunakan 202, bukan 200, karena resource menerima pekerjaan yang secara konseptual dapat diproses terpisah. Walaupun mock implementation menyelesaikan statistik dengan cepat, kontrak 202 dan endpoint status menggambarkan pola asynchronous ingestion.

Status retrieval menggunakan 200 karena server berhasil menemukan dan merepresentasikan job. Invalid amount menggunakan 400 karena payload melanggar kontrak request. Missing atau invalid API key menggunakan 401 karena client belum terautentikasi. Unknown job maupun quarantine record menggunakan 404 karena resource target tidak ada.

## 9.3 Reliability dan Traceability

Standard error contract mengurangi parsing khusus pada client. Request ID menghubungkan response dan log, sedangkan process time membantu menemukan request lambat. Generic 500 handler mencegah stack trace bocor ke client tetapi tetap menulis detail exception pada server log.

Client harus memiliki timeout agar tidak menunggu tanpa batas. Nilai timeout perlu lebih besar dari latency normal dan dievaluasi berdasarkan pengukuran. Retry GET relatif aman karena operasi hanya membaca state. Retry POST tidak boleh dilakukan secara buta: response yang hilang tidak selalu berarti server gagal memproses batch, sehingga pengiriman ulang dapat membuat duplikat.

Implementasi ini mendeteksi `tx_id` yang sudah tersimpan dan mengarantinanya sebagai duplicate, tetapi belum menyediakan idempotency key per request. Sistem produksi sebaiknya menerima `Idempotency-Key`, menyimpan hasil request, dan mengembalikan response yang sama ketika client mengulang request identik. Retry sebaiknya memakai exponential backoff dan jitter untuk mencegah lonjakan request bersamaan.

Rate limiting belum diterapkan. Pada sistem nyata, pembatasan per client membantu melindungi service dari overload dan abuse. Service lokal juga hanya berjalan sebagai satu process dengan in-memory state, sehingga restart menyebabkan data hilang dan process failure menghentikan availability. Database, queue, multiple instances, health check, dan monitoring dibutuhkan untuk availability yang lebih tinggi.

<div style="page-break-after: always;"></div>

# HALAMAN 10 - CONCLUSION AND REFLECTION

## 10.1 Kesimpulan

E-Commerce Fraud Detection Ingestion Pipeline menunjukkan integrasi REST, HTTP, JSON, authentication, validation, status code, dan observability dalam use case data science. Lima endpoint memiliki tujuan yang terpisah dan error contract yang konsisten. Postman collection menyediakan urutan pengujian sukses, gagal, dataset management, dan reliability. Mermaid, evidence guide, serta Wireshark guide mendukung dokumentasi komunikasi dari client sampai server.

Kesimpulan final mengenai hasil pengujian: **[ISI SETELAH SELURUH EVIDENCE DIKUMPULKAN]**

## 10.2 Keterbatasan Proyek

- Storage hanya berada di memori dan seluruh data hilang ketika server restart.
- Tidak ada asynchronous worker nyata; status completed merupakan simulasi lokal.
- Tidak ada database untuk persistence dan query historis.
- Komunikasi tidak memakai TLS.
- API key default bukan production authentication.
- Tidak ada rate limiter.
- Tidak ada distributed tracing.
- Tidak ada persistent audit trail.
- Satu local process menjadi single point of failure.
- Wireshark localhost bergantung pada Npcap dan konfigurasi adapter.

## 10.3 Potensi Pengembangan

Tahap berikutnya dapat menggunakan PostgreSQL untuk storage, Redis atau message queue untuk buffering, dan background workers untuk pemrosesan asynchronous. HTTPS/TLS serta OAuth2 atau JWT diperlukan untuk security. Idempotency key, rate limiting, timeout policy, dan retry dengan exponential backoff akan meningkatkan reliability.

Observability dapat dikembangkan melalui Prometheus metrics, centralized structured logs, dan OpenTelemetry. Docker mempermudah environment consistency, sedangkan automated unit, integration, dan contract tests dapat dijalankan dalam CI/CD sebelum deployment.

## 10.4 Refleksi Pembelajaran

Proyek ini memperlihatkan bahwa communication protocol bukan hanya proses mengirim data. Kontrak schema, authentication, method, status code, correlation identifier, timing, retry behavior, dan evidence sama pentingnya dengan endpoint itu sendiri. Data engineering yang andal dimulai dari ingestion boundary yang dapat memisahkan data bersih dan bermasalah serta menjelaskan setiap kegagalan kepada client.

Refleksi personal setelah demo dan pengujian: **[ISI DENGAN PENGALAMAN AKTUAL MAHASISWA]**

## 10.5 Referensi Artefak

- Source code dan dokumentasi: [https://github.com/myuzakie/UAS_FARHAN_MUZAKI](https://github.com/myuzakie/UAS_FARHAN_MUZAKI.git)
- Video demonstrasi: [https://www.youtube.com/myuzakie](https://www.youtube.com/myuzakie)
- Postman collection: `postman/collection.json`
- Architecture source: `docs/architecture.mmd`
- Data flow source: `docs/data-flow.mmd`
- Evidence procedure: `docs/evidence-guide.md`
- Traffic procedure: `docs/wireshark-guide.md`
