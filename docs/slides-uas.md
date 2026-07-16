# Slide 1 - Judul dan Identitas

## E-Commerce Fraud Detection Ingestion Pipeline

- UAS Communication Protocol
- Nama: Muhamad Farhan Muzaki
- NIM: 25120500015
- Program Studi Sains Data, Universitas Cakrawala
- GitHub: https://github.com/myuzakie/UAS_FARHAN_MUZAKI
- YouTube: https://www.youtube.com/myuzakie

**Speaker notes:** Perkenalkan identitas, mata kuliah, dan tujuan demo. Jelaskan bahwa seluruh transaksi bersifat sintetis dan proyek berfokus pada ingestion protocol, bukan model machine learning.

---

# Slide 2 - Masalah dan Use Case

- Fraud detection membutuhkan transaksi yang konsisten dan traceable.
- Risiko ingestion: malformed JSON, amount negatif, duplikat, auth failure, dan communication error.
- Use case: API Ingestion Dataset menggunakan REST, HTTP, dan JSON.
- Output: clean dataset, quarantine dataset, job status, dan standardized errors.

**Speaker notes:** Hubungkan kualitas data dengan kualitas analisis fraud. Jelaskan ruang lingkup mock backend dan alasan API ingestion relevan bagi data science.

---

# Slide 3 - Arsitektur, Data Flow, dan Protokol

- Postman -> HTTP/JSON -> middleware -> API key -> validation -> FastAPI service.
- Valid transaction -> clean dataset; duplicate/mock invalid record -> quarantine.
- Job statistics disimpan dalam memory.
- REST dipilih karena interoperable, stateless per request, mudah diuji, dan cocok untuk batch.
- WebSocket, MQTT, dan gRPC tidak diperlukan untuk skala mini project.

**Visual:** Masukkan `architecture.png` dan ringkasan numbered data flow.

**Speaker notes:** Tunjukkan request-response boundary, lima komponen utama, dan alasan REST lebih proporsional untuk kebutuhan proyek.

---

# Slide 4 - Endpoint dan Alur Demo

| Method | Endpoint | Status Sukses |
|---|---|---:|
| POST | `/api/v1/ingest` | 202 |
| GET | `/api/v1/ingest/status/{job_id}` | 200 |
| GET | `/api/v1/datasets` | 200 |
| GET | `/api/v1/datasets/quarantine` | 200 |
| DELETE | `/api/v1/datasets/quarantine/{tx_id}` | 200 |

Demo: valid ingestion -> simpan job ID -> check status -> lihat clean/quarantine -> delete quarantine.

**Speaker notes:** Buka Swagger secara singkat lalu pindah ke Postman. Jelaskan API key tersimpan sebagai collection variable dan nilainya disembunyikan.

---

# Slide 5 - Success dan Failure Testing

- Success 1: batch valid -> HTTP 202, job ID, request ID.
- Success 2: existing job -> HTTP 200 dan processing statistics.
- Failure 1: amount -50000 -> HTTP 400 `VALIDATION_ERROR`.
- Failure 2: API key hilang -> HTTP 401 `UNAUTHORIZED`.
- Reliability: unknown job/record -> HTTP 404.

**Visual:** Masukkan `success-01.png`, `success-02.png`, `failure-01.png`, dan `failure-02.png` setelah evidence nyata tersedia.

**Speaker notes:** Jalankan success requests lebih dahulu, lalu failure requests. Soroti Postman tests dan pastikan tidak ada stack trace pada client.

---

# Slide 6 - Observability, Reliability, dan Wireshark

- `X-Request-ID` menghubungkan Postman response dan terminal log.
- `X-Process-Time-Ms` mengukur application processing duration.
- Structured log: timestamp, method, path, status, duration.
- Wireshark: Npcap Loopback Adapter dan filter `tcp.port == 8000`.
- Retry GET lebih aman; retry POST memerlukan idempotency strategy.
- Limitasi: HTTP tanpa TLS, in-memory state, dan single local process.

**Visual:** Masukkan `observability-log.png` dan `wireshark-capture.png` setelah capture nyata.

**Speaker notes:** Cocokkan request ID pada layar. Jika capture terbatas, jelaskan kondisi aktual tanpa membuat klaim payload yang tidak terlihat.

---

# Slide 7 - Kesimpulan dan Pengembangan

- REST API berhasil memodelkan ingestion, status, clean data, dan quarantine.
- Kontrak HTTP dan error yang konsisten meningkatkan reliability dan debuggability.
- Keterbatasan: tidak ada database, worker, TLS, production auth, rate limiter, atau distributed tracing.
- Pengembangan: PostgreSQL, Redis/queue, worker, HTTPS, OAuth2/JWT, idempotency key, Prometheus, OpenTelemetry, Docker, dan automated tests.

**Speaker notes:** Ringkas pembelajaran protocol dan data ingestion. Nyatakan status evidence, GitHub, serta video sesuai hasil aktual.

---

# Rundown Video Maksimum 10 Menit

| Waktu | Materi |
|---|---|
| Menit 0-1 | Identitas dan problem statement |
| Menit 1-2 | Architecture dan protocol selection |
| Menit 2-5 | Success demo: ingestion, status, dan dataset |
| Menit 5-7 | Failure demo: validation, unauthorized, dan 404 |
| Menit 7-9 | Structured logs, request ID, Wireshark, dan repository |
| Menit 9-10 | Conclusion, limitations, dan improvements |
