# Dokumentasi Chatbot Clovie (Modul AI AE-2)

Dokumen ini mencatat apa saja yang sudah dikerjakan pada modul chatbot `clovervet_ai` dan panduan
integrasi untuk setiap anggota tim. Penjelasan teknis per fitur ada di [README.md](README.md).

| | |
|---|---|
| Modul | `clover-vet-genai-engineer/clovervet-chatbot` (Python) |
| Penanggung jawab | Saphira (AE-2, integrasi Gemini dan Generative AI) |
| Status per | 25 November 2026 |
| Uji otomatis | 210 uji lulus (`python -m pytest -q tests`) |
| Backend yang diacu | `clover-vet-ai-fullstack` branch `be/api-lanjutan`, commit `44ceb7e` (revisi Alda 25 Nov) |

Daftar isi:
1. [Gambaran sistem](#1-gambaran-sistem)
2. [Yang sudah dikerjakan](#2-yang-sudah-dikerjakan)
3. [Kontrak modul (dibaca semua)](#3-kontrak-modul-dibaca-semua)
4. [Panduan integrasi per anggota tim](#4-panduan-integrasi-per-anggota-tim)
5. [Yang masih terbuka](#5-yang-masih-terbuka)
6. [Peta file](#6-peta-file)

---

## 1. Gambaran sistem

```
Pelanggan (WhatsApp / web)
   │ pesan
   ▼
[Belum ada: penerima pesan masuk]  ── lihat bagian 5, poin 1
   │ bot.handle(pesan, state, channel, sender_phone, message_id)
   ▼
ChatbotAI (engine.py) ────────────────────────────────────────────┐
   │ 1. Cek darurat: aturan kata kunci + model AE-1                │
   │ 2. Router intent: model AE-1 (Hanna), cadangan kata kunci     │
   │ 3. Alur: sapaan, info, konsultasi, booking, handover          │
   │ 4. Balasan dari template persona Clovie (messages.py)         │
   │                                                               │
   ├── Gemini (llm.py): FAQ, ekstraksi data booking, konsultasi    │
   │     nama & nomor HP disamarkan dulu (masking.py)              │
   └── Backend Alda (ports.py, header X-Service-Key):              │
         GET  /api/chatbot/layanan   katalog harga                 │
         GET  /api/config            aturan booking + layanan aktif│
         GET  /api/availability      slot                          │
         POST /api/bookings          buat booking                  │
   ◄────────────────────────────────────────────────────────────────┘
ChatResult: reply / bubbles, state (disimpan FS), events (handover, darurat, booking)
```

Prinsipnya hybrid (Spesifikasi bagian 5): model intent AE-1 menentukan maksud pesan, aturan menangani
darurat dan alur booking, dan Gemini hanya dipakai di tempat yang memang butuh bahasa bebas. Modul ini
tidak menyimpan apa pun. State percakapan dikembalikan ke pemanggil untuk disimpan.

---

## 2. Yang sudah dikerjakan

### 2.1 Alur booking tidak lagi memaksa

Masalah awal: "aku mau konsultasi dong" langsung dimasukkan ke form booking, dan "kak aku ga mau booking"
dibaca sebagai jawaban nomor HP.

- "Mau konsultasi" tanpa kata booking tidak langsung membuka form. Clovie mengajak pelanggan bercerita dulu.
- Penolakan seperti "ga mau booking", "belum mau daftar", dan "bukan mau booking" menghentikan form di
  langkah mana pun (`parsers.refuses_booking`).
- Setelah pelanggan menolak, tawaran booking tidak diulang di percakapan itu.

### 2.2 Persona Clovie

Gaya dan aturan percakapan disamakan dengan agen Clovie di AI-Sales-Agent, tetapi setiap pesan tetap
lewat router intent dulu. Semua kalimat ada di satu file, [messages.py](clovervet_ai/messages.py).

- Gaya: seperti admin klinik di WhatsApp. Memakai "saya" dan "kak", kata santai (buat, kalo, udah, aja),
  emoji 😊 🙏 🥰 🐾 secukupnya, tanpa markdown, dan satu pertanyaan per balasan.
- Balasan dipecah per bubble (baris kosong `\n\n`, tersedia sebagai `ChatResult.bubbles`).
- Tanpa tombol balasan cepat secara bawaan; pilihan ditulis di kalimat. Tombol bisa dinyalakan lagi dengan
  `QUICK_REPLIES=1`.
- Sapaan menyesuaikan waktu dan tidak diulang. Nama pelanggan hanya muncul di recap booking. Jam ditulis
  natural ("jam setengah 2 siang"), dan parser juga memahami bentuk itu.
- Balasan positif apa pun setelah recap ("udah bener kak makasih") dianggap konfirmasi.
- Skenario khusus: "pikir-pikir"/"mahal" dibujuk sekali lalu dilepas, ucapan duka tanpa promosi, kabar baik
  ditanggapi, komplain diteruskan ke admin, dan harga diskon dari dokter tidak dikoreksi.
- **Satu aturan Clovie sengaja tidak diikuti:** Clovie tidak mengaku manusia. Kalau ditanya "ini bot?",
  jawabannya jujur bahwa ia asisten otomatis, lalu menawarkan admin.

### 2.3 Konsultasi singkat oleh Gemini

Keluhan kesehatan ("kucingku muntah 2 kali tadi pagi") dan lanjutan ceritanya dijawab Gemini dengan
penjelasan umum yang menenangkan, lalu ditutup tawaran pemeriksaan.

- **Isinya berasal dari pengetahuan umum Gemini, bukan data klinik.** Ini keputusan tim dan menyimpang dari
  aturan awal "Gemini hanya menjawab dari data terverifikasi".
- Pengaman:
  - Prompt melarang diagnosis pasti, nama obat atau dosis, tindakan medis di rumah, dan janji sembuh.
  - Jawaban yang tetap menyebut obat atau takaran dibuang dan diganti template.
  - Pertanyaan obat/dosis tidak dikirim ke Gemini sama sekali.
  - Gemini menilai urgensi: `darurat` masuk alur darurat, `segera` menambah satu peringatan "bawa hari ini".
  - Kalau Gemini mati, bot kembali ke template medis.
- Empati, saran ke dokter, dan tawaran tegas hanya sekali per percakapan; selanjutnya tawaran ringan.

### 2.4 Kontrol pasca tindakan dan pengingat puasa

- Keluhan setelah tindakan ("habis vaksin kok lemas", "jahitan steril basah") ditawari kontrol pasca tindakan
  **gratis** (maksimal 7 hari), bukan konsultasi berbayar. Catatan "Kontrol pasca tindakan (gratis)" beserta
  keluhannya ikut masuk ke booking.
- Booking steril dan scaling ditutup dengan pengingat puasa.
- Datanya ada di `clinic_info.json` (`syarat_tindakan`, `pengingat_puasa`, `kontrol_pasca_tindakan`) dan
  **masih perlu konfirmasi PIC klinik**, karena angkanya diambil dari prompt Clovie (data workshop).

### 2.5 Penggunaan model intent AE-1 dan penanganan darurat

**File model AE-1 (`models/best_model.joblib`) tidak diubah.** Yang diubah adalah cara chatbot memakainya:

| Bagian | Sebelum | Sekarang |
|---|---|---|
| Ambang intent | 0,30; di bawahnya aturan kata kunci jadi pendapat kedua | Tetap |
| Tebakan "darurat" dari model | Darurat bila skor ≥ 0,20 | ≥ 0,35: langsung darurat. 0,20 sampai 0,35 (model ragu) dan Gemini aktif: masuk konsultasi, Gemini yang menilai urgensinya; kalau Gemini gagal tetap darurat. Gemini mati: darurat mulai 0,20 |
| Kata kunci darurat | Kejang, pingsan, keracunan, dll. | Ditambah: racun, menelan cokelat/bawang/benang, napas lewat mulut, ngos-ngosan, ga bisa berdiri, digigit ular, gusi pucat, perut bengkak keras, BAB berdarah, susah melahirkan, dll. |
| Gejala ringan untuk konsultasi | Hanya kata medis di aturan kata kunci | Ditambah daftar gejala umum (gatal, bersin, kutu, belekan, pincang, dll.) |

Alasannya diukur langsung pada model: darurat asli mendapat skor 0,24 sampai 0,33 ("digigit ular",
"ga bisa berdiri", "ngos-ngosan"), sedangkan keluhan ringan 0,19 sampai 0,25 ("bulunya kusam", "buruk rupa").
Model belum bisa membedakan keduanya, sehingga keluhan ringan sempat di-handover sebagai darurat. Lihat
panduan untuk Hanna di bagian 4.4.

### 2.6 Handover tanpa menyuruh chat nomor WhatsApp

Pelanggan sudah chat di nomor klinik, jadi kalimat "silakan chat WhatsApp admin di 0813…" dihapus dari semua
balasan. Handover sekarang memberi tahu bahwa admin akan membalas di chat yang sama. Info yang tidak ada di
data (diskon, pertanyaan di luar data) langsung diteruskan ke admin, sesuai aturan handover Clovie.

### 2.7 Penyesuaian dengan revisi backend Alda (25 Nov)

- `harga` diterima sebagai integer (dan string untuk backend lama).
- Aturan booking dibaca dari `GET /api/config` (`BookingRules.from_backend`).
- Layanan yang nonaktif di backend (`cek_laboratorium`, `dental_scaling`) tidak ditawarkan dan langsung
  diteruskan ke admin di pesan pertama. Sebelumnya, layanan ini baru ditolak backend setelah semua data
  booking terkumpul.
- Peta kode layanan disamakan dengan tabel `layanan`. Perbaikan penting: `cek_lab` → `cek_laboratorium`.
- Baris katalog kembar dibuang, untuk berjaga-jaga bila tabel di-seed dua kali.
- Modul tetap jalan di backend lama (tanpa `/api/config`).

### 2.8 Nama klinik dan Google Maps

Setiap balasan yang mengarahkan pasien ke klinik (darurat, konsultasi "segera", booking berhasil, lokasi)
menyebut **Clover Vet Pamulang** dan link Google Maps `https://maps.app.goo.gl/q8Ba29752BoHyEUt9`. Link di
`clinic_info.json` juga diganti dengan link ini, karena sebelumnya berbeda.

### 2.9 `cli.py` untuk mencoba di terminal

`python cli.py`, satu mode tanpa opsi, seperti `cli.py` di AI-Sales-Agent:

- **Tidak menulis apa pun ke database.** Percakapan dan booking hanya di memori, dengan kode booking `CLI-0001`
  dst., dan hilang saat program ditutup.
- Hanya **membaca** katalog, slot, dan `/api/config` dari backend. Karena itu backend Node harus menyala.
- Pelanggan memakai nomor dummy `6281234567890` di saluran WhatsApp.

### 2.10 Pengujian

210 uji otomatis. Setiap skenario percakapan dijalankan dua kali: dengan model AE-1 asli dan dengan baseline
kata kunci. `tests/fake_backend.py` meniru API Alda, termasuk mode `legacy=True` untuk backend lama. Semua uji
memakai Gemini tiruan; perilaku dengan Gemini asli sudah dicoba manual lewat CLI.

---

## 3. Kontrak modul (dibaca semua)

### 3.1 Memanggil chatbot

```python
from dataclasses import replace
from clovervet_ai.config import AISettings, BookingRules
from clovervet_ai.engine import ChatbotAI
from clovervet_ai.intents import build_classifier
from clovervet_ai.knowledge import KnowledgeBase
from clovervet_ai.llm import build_llm
from clovervet_ai.ports import HttpBookingPort

# dibuat sekali saat server menyala
cfg = AISettings.from_env()
port = HttpBookingPort(BACKEND_URL, SERVICE_KEY)
cfg = replace(cfg, rules=BookingRules.from_backend(port.fetch_config(), cfg.rules))
kb = KnowledgeBase.from_backend(port, ttl_s=cfg.catalog_ttl_s)
classifier = build_classifier("models/best_model.joblib")
llm = build_llm(cfg.gemini_api_key, cfg.gemini_model, cfg.gemini_timeout_s)

# per pesan masuk: ChatbotAI baru (murah), komponen berat dipakai bersama
bot = ChatbotAI(classifier, llm, kb, port, cfg)
result = bot.handle(pesan, state_dari_db, channel="whatsapp",
                    sender_phone="6281234567890", message_id=id_pesan_whatsapp)
```

- `state_dari_db`: dict hasil `result.state` dari pesan sebelumnya untuk room yang sama, atau `None` untuk
  percakapan baru. Simpan apa adanya (JSON).
- `channel`: `"whatsapp"` atau `"web"`. Backend memetakannya ke `chatbot_whatsapp`/`chatbot_web`.
- `sender_phone`: nomor pengirim WhatsApp. Kalau diisi, nomor HP tidak ditanyakan.
- `message_id`: ID pesan unik, dipakai sebagai dasar kunci idempotensi booking.

### 3.2 Hasil (`ChatResult`)

| Field | Isi |
|---|---|
| `reply` | Teks balasan utuh, atau `None` bila bot harus diam (sedang ditangani admin) |
| `bubbles` | `reply` dipecah per bubble; kirim satu per satu |
| `state` | Simpan untuk pesan berikutnya |
| `intent`, `intent_score` | Intent pesan ini (lihat 3.4) |
| `events` | Kejadian yang perlu ditindaklanjuti (lihat 3.3) |
| `quick_replies` | Kosong secara bawaan (`QUICK_REPLIES=1` untuk menyalakan) |
| `used_llm`, `guided_mode` | Gemini dipakai / Gemini gagal dan balasan memakai cadangan |

### 3.3 Event

| `type` | Arti | Yang perlu dilakukan pemanggil |
|---|---|---|
| `handover` | Diteruskan ke admin. Ada `reason` dan `booking_draft` (data booking yang sudah terkumpul, bila ada) | Matikan chatbot untuk room ini (`chatbot_aktif = false`) dan beri tahu admin |
| `emergency` | Darurat (selalu disertai `handover` dengan `reason = "darurat"`) | Notifikasi admin dengan prioritas tertinggi |
| `forward_to_admin` | Pelanggan menulis saat percakapan dipegang admin; bot diam | Tidak perlu membalas; pesan cukup dicatat |
| `booking_created` | Booking berhasil; ada `booking_code` dan `payload` | Booking sudah tersimpan lewat `POST /api/bookings`; opsional: segarkan dashboard |

Nilai `reason` handover: `minta_admin`, `darurat`, `tidak_dipahami`, `komplain`, `ubah_booking_lama`,
`harga_perlu_admin`, `info_tidak_tersedia`, `keperluan_<kode>` (layanan tidak bisa dibooking lewat chat),
`layanan_ditolak_backend`, `backend_tidak_tersedia`, `duplikat_booking`, `data_ditolak_backend` (+ `fields`).

### 3.4 Nilai `intent`

Delapan label AE-1 (`sapaan`, `booking`, `tanya_layanan`, `tanya_harga`, `tanya_jam_lokasi`, `darurat`,
`minta_admin`, `di_luar_konteks`) ditambah empat nilai dari engine: `konsultasi`, `kontrol_pasca_tindakan`,
`identitas_bot`, `berduka`. Kolom `pesan.intent` di backend bertipe `VARCHAR(30)` tanpa batasan nilai, jadi
aman disimpan.

### 3.5 Environment

| Variabel | Bawaan | Isi |
|---|---|---|
| `GEMINI_API_KEY` | kosong | Kosong = mode terpandu tanpa Gemini |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | |
| `GEMINI_TIMEOUT_S` | 10 | |
| `INTENT_THRESHOLD` | 0.30 | Ambang keyakinan model AE-1 |
| `EMERGENCY_THRESHOLD` | 0.20 | Ambang bawah tebakan darurat model |
| `CATALOG_TTL_S` | 600 | Cache katalog harga dari backend |
| `QUICK_REPLIES` | 0 | 1 = kirim tombol balasan cepat |
| `BACKEND_URL`, `SERVICE_KEY` | | Dipakai `cli.py` dan pemanggil `HttpBookingPort` |

---

## 4. Panduan integrasi per anggota tim

### 4.1 Alda (backend dan database)

Endpoint backend yang dipakai chatbot (semua dengan header `X-Service-Key`):

| Endpoint | Dipakai untuk |
|---|---|
| `GET /api/chatbot/ping` | Cek kunci (CLI) |
| `GET /api/chatbot/layanan` | Katalog harga untuk FAQ dan jawaban harga (cache 10 menit) |
| `GET /api/config` | Aturan booking dan daftar layanan booking yang aktif |
| `GET /api/availability?service=&date=` | Slot kosong |
| `POST /api/bookings` | Buat booking (format error `{"error": {"kode", "pesan", "detail": {"fields"}}}` sudah ditangani) |
| `POST /api/chatbot/pesan`, `GET /api/chatbot/status/:room_id` | Tersedia di `HttpBookingPort` (`log_message`, `chatbot_status`) untuk pencatatan riwayat dan saklar takeover |

Yang perlu dari sisi backend:

1. **Restart backend dan seed ulang `harga_layanan`** dengan revisi 25 Nov. Backend yang terakhir dicek
   masih versi lama: `/api/config` 404, harga masih string, dan "Operasi umum" masih ada.
2. **Penerima pesan masuk WhatsApp (webhook Evolution).** Belum ada komponen yang menerima pesan pelanggan
   lalu memanggil chatbot. Usulan alurnya (lihat juga bagian 5):
   1. Webhook menerima pesan, lalu mencatatnya (`catatPesan`).
   2. Kalau `chatbot_aktif` = true, panggil layanan chatbot Python dengan `room_id`, teks, `sender_phone`,
      `message_id`, dan `state` terakhir.
   3. Simpan `state` yang dikembalikan, lalu kirim `bubbles` satu per satu lewat `kirimTeksWhatsApp`,
      dengan jeda singkat dan indikator mengetik seperti AI-Sales-Agent.
   4. Catat balasan chatbot, lalu proses `events` (tabel 3.3).
3. **Tempat menyimpan `state` chatbot.** `state` adalah dict JSON per `room_id`, misalnya kolom
   `percakapan.state_chatbot JSONB`. Endpoint `/api/chatbot/sesi/:room_id` yang ada memakai nama field DS
   (`nama_owner`, `no_hp`, …) dan logika tahapnya sendiri, jadi bentuknya berbeda dengan state chatbot.
   Perlu diputuskan bersama: memakai kolom JSON terpisah (paling sederhana), atau menyesuaikan salah satunya.
4. **Saat `events` berisi `handover`:** set `chatbot_aktif = false`, sama seperti `PATCH /api/chat/:room_id/chatbot`.
   Admin mengaktifkan kembali dari dashboard. Pelanggan juga bisa kembali ke bot dengan mengetik "menu".
5. **Pertanyaan:** tabel `layanan` punya kode baru `cukur` (jalur grooming), tetapi `clinic_info.json` belum
   memetakan keperluan ke kode itu, jadi permintaan cukur dibooking sebagai `grooming`. Perlukah `cukur`
   dipisah? Kalau ya, pemetaannya bisa dibuat seperti `vaksinasi` (berdasarkan kata yang disebut pelanggan).
6. **Klasifikasi intent ganda.** `services/intent.js` memanggil `INTENT_API_URL/predict` untuk setiap pesan
   pelanggan, sementara chatbot juga menjalankan model AE-1 sendiri. Keduanya memakai model yang sama, jadi
   hasilnya konsisten. Kalau ingin hemat, backend bisa menyimpan `result.intent`/`intent_score` dari chatbot.

### 4.2 Putri (frontend dan integrasi aplikasi)

- **Kirim per bubble.** Kirim `result.bubbles` sebagai pesan terpisah, bukan `result.reply` utuh. Di
  WhatsApp, beri jeda sekitar 1 sampai 5 detik sebanding panjang teks dan tampilkan "sedang mengetik"
  (`sendPresence` di Evolution), seperti `whatsapp.py` di AI-Sales-Agent. Di web chat, render setiap bubble
  sebagai balon chat sendiri.
- **Gabungkan pesan beruntun (debounce).** Pelanggan WhatsApp sering mengirim beberapa pesan pendek
  berturut-turut. Tahan sekitar 8 detik, gabungkan dengan baris baru, lalu panggil chatbot sekali. Contohnya
  ada di `main.py` AI-Sales-Agent (`BUFFER_SECONDS`).
- **`reply = None`:** jangan kirim apa pun (percakapan sedang dipegang admin).
- **Tombol balasan cepat** mati secara bawaan. Kalau web chat ingin menampilkannya, nyalakan
  `QUICK_REPLIES=1` dan kirim teks tombolnya sebagai pesan biasa saat ditekan.
- **Link Google Maps** dikirim sebagai bubble sendiri, supaya WhatsApp menampilkan pratinjau peta.
- **Dashboard Chat (`Chatbot.jsx`):** tampilkan tanda khusus untuk room dengan `reason = darurat` dan
  sebutkan alasan handover (tabel 3.3) supaya admin tahu konteksnya. `booking_draft` di event handover
  berisi data yang sudah dikumpulkan bot, sehingga admin tidak perlu bertanya ulang.
- **Mencoba alur chatbot tanpa WhatsApp:** `python cli.py` (backend harus menyala). CLI tidak menulis ke
  database.

### 4.3 Ironia (UI/UX)

- **Semua kalimat bot ada di satu file,** [clovervet_ai/messages.py](clovervet_ai/messages.py). Kalimat bisa
  ditinjau dan diubah di sana tanpa menyentuh logika. Panduan gaya ada di docstring file itu.
- **Aturan gaya Clovie:** satu pertanyaan per balasan di bubble terakhir, maksimal 2 sampai 3 emoji, tanpa
  markdown atau bullet, tanpa tanda "—", jam ditulis natural, dan pilihan ditulis di kalimat (bukan tombol).
- **Pemisah bubble** adalah baris kosong (`\n\n`). Satu bubble sebaiknya pendek (target kurang dari 40 kata).
- **Yang perlu dirancang di sisi tampilan:**
  - Penanda percakapan darurat dan percakapan yang di-handover di daftar chat admin.
  - Cara admin mengembalikan percakapan ke chatbot.
  - Tampilan bubble dan indikator mengetik di web chat, bila ada.
- **Keputusan desain yang perlu diketahui:** Clovie jujur bila ditanya apakah ia bot (bagian 2.2). Tombol
  balasan cepat dimatikan supaya terasa seperti chat dengan admin; bisa dinyalakan lagi bila desain web chat
  membutuhkannya.

### 4.4 Hanna (model intent AE-1 dan koordinasi)

Cara chatbot memakai model:

- Model dimuat dari `models/best_model.joblib` (Pipeline TF-IDF + LinearSVC, scikit-learn 1.6.1).
  Input model = `preprocessing.preprocess_for_model(teks)`, yang disalin persis dari notebook training.
  Skor = softmax dari `decision_function` (atau `predict_proba` bila model nanti dikalibrasi).
- Label kelas harus tetap 8 label yang sama (bagian 3.4). Label baru akan ditolak saat model dimuat, dan
  chatbot otomatis jatuh ke baseline kata kunci.
- Ambang: intent 0,30. Darurat memakai tiga lapis (bagian 2.5).

Permintaan untuk pelatihan ulang model:

1. **Kelas darurat.** Dataset di repo hanya 100 baris dengan 1 contoh darurat. Darurat asli dan keluhan ringan
   saat ini mendapat skor yang tumpang tindih (sekitar 0,2 sampai 0,3). Tolong tambahkan contoh darurat yang
   tidak memakai kata kunci jelas ("digigit ular", "ga bisa berdiri", "napasnya ngos-ngosan") dan contoh
   keluhan ringan sebagai pembanding ("bulunya kusam", "gatal-gatal terus").
2. **Keluhan kesehatan ringan.** Saat ini sebagian tersebar ke `minta_admin`, `booking`, atau `sapaan`. Kalau
   memungkinkan, satukan ke `di_luar_konteks` atau buat label baru (misalnya `konsultasi`). Label baru perlu
   dikabarkan dulu, karena chatbot harus menyesuaikan.
3. **Kalibrasi skor** (`CalibratedClassifierCV`), supaya skor lebih bisa dipercaya sebagai probabilitas.
4. Setelah model baru siap, jalankan `python -m pytest -q tests`. Setiap skenario diuji dengan model asli,
   jadi perubahan perilaku langsung terlihat.
5. Backend memanggil `INTENT_API_URL/predict` (`services/intent.js`) dan mengharapkan respons
   `{intent, top_score, score_margin, accepted}`. Pastikan layanan API itu memakai model dan preprocessing
   yang sama dengan file di repo ini.

### 4.5 Bening (data science)

Data yang dipakai chatbot dan butuh konfirmasi atau pembaruan:

| Data | Lokasi | Status |
|---|---|---|
| Katalog layanan dan harga | Tabel `harga_layanan` (di-seed dari JSON DS oleh `seedHargaLayanan.js`) | Dipakai langsung. Harga promo dan syarat promo ikut tampil |
| Jam operasional | `clinic_info.json` | Perlu konfirmasi PIC |
| Antar jemput gratis < 3 km | `clinic_info.json` | Perlu konfirmasi PIC |
| Syarat steril, scaling, vaksin | `clinic_info.json` → `syarat_tindakan` | Perlu konfirmasi PIC (diambil dari prompt Clovie) |
| Pengingat puasa | `clinic_info.json` → `pengingat_puasa` | Perlu konfirmasi PIC |
| Kontrol pasca tindakan gratis, maksimal 7 hari | `clinic_info.json` → `kontrol_pasca_tindakan` | Perlu konfirmasi PIC |
| Jadwal dokter (drh. Indra libur Rabu) | `clinic_info.json` | Dari notebook analisis Bening |
| Sinonim keperluan booking | `clinic_info.json` → `keperluan_booking[].sinonim` | Bisa ditambah dari data chat nyata |

Yang bisa dibantu:

1. Konfirmasi data bertanda "perlu konfirmasi PIC". Cukup ubah `clinic_info.json`; kode tidak perlu disentuh.
2. Bantu Hanna memperbanyak dataset intent, terutama darurat dan keluhan ringan (bagian 4.4).
3. Tambahkan sinonim keperluan dari kata-kata pelanggan sungguhan (misalnya "mandi kutu", "potong kuku")
   supaya keperluan lebih sering tertebak tanpa Gemini.
4. Bila ada perubahan harga di JSON DS, seed ulang tabel `harga_layanan`. Chatbot membaca ulang katalog paling
   lambat 10 menit kemudian.

---

## 5. Yang masih terbuka

1. **Belum ada layanan HTTP untuk chatbot dan belum ada webhook WhatsApp yang memanggilnya.** Modul ini masih
   berbentuk library Python. Usulan: AE-2 membuat layanan kecil (misalnya FastAPI, `POST /chatbot/balas`)
   yang membungkus `bot.handle()`, dan backend memanggilnya dari webhook (bagian 4.1 poin 2). Perlu
   disepakati bersama Alda dan Putri.
2. **Tempat menyimpan state chatbot** (bagian 4.1 poin 3).
3. **Data klinik bertanda "perlu konfirmasi PIC"** (bagian 4.5).
4. **Isi konsultasi Gemini** sebaiknya ditinjau dokter klinik lewat beberapa contoh percakapan sebelum dipakai
   pelanggan (bagian 2.3).
5. **Model AE-1 untuk kelas darurat** (bagian 4.4).
6. **Kode layanan `cukur`** (bagian 4.1 poin 5).
7. `clovervet_ai/evaluation.py` (set evaluasi prompt Gemini) tidak dipakai kode maupun uji di repo ini;
   notebook yang memakainya tidak ada di repo. Simpan bila notebook itu masih dipakai, atau hapus.
8. Folder `clovervet-chatbot/` belum pernah di-commit ke repo `clover-vet-genai-engineer`.

---

## 6. Peta file

| File | Isi |
|---|---|
| `clovervet_ai/engine.py` | Alur percakapan: darurat, routing, konsultasi, booking, handover |
| `clovervet_ai/intents.py` | Router intent (model AE-1 + kata kunci), daftar darurat, gejala, skenario khusus |
| `clovervet_ai/preprocessing.py` | Preprocessing AE-1, sama persis dengan notebook training |
| `clovervet_ai/messages.py` | Semua kalimat Clovie |
| `clovervet_ai/prompts.py`, `llm.py`, `schemas.py` | Prompt, klien, dan skema keluaran Gemini (FAQ, ekstraksi, konsultasi) |
| `clovervet_ai/knowledge.py`, `data/clinic_info.json` | Info klinik, keperluan booking, katalog dari backend |
| `clovervet_ai/ports.py` | Klien API backend Alda dan peta kode layanan |
| `clovervet_ai/config.py` | Pengaturan dan aturan booking (bisa dibaca dari `/api/config`) |
| `clovervet_ai/state.py` | Conversation state |
| `clovervet_ai/parsers.py`, `textnorm.py`, `masking.py` | Parser jawaban, normalisasi teks informal, penyamaran data pribadi |
| `models/best_model.joblib` | Model intent AE-1 (Hanna) |
| `cli.py` | Mencoba chatbot di terminal (tanpa menulis ke database) |
| `tests/` | 210 uji; `fake_backend.py` meniru API Alda |
