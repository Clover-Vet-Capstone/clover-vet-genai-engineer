# clovervet_ai: Modul AI Chatbot Clover Vet (AE-2)

Modul bagian AI chatbot Clover Vet: integrasi Gemini API untuk pertanyaan umum dan alur
booking appointment, memakai model intent AE-1 sebagai router. Modul ini tidak berisi frontend,
backend, atau database. Backend memanggilnya lewat layanan HTTP (`server.py`) dan menyimpan state-nya sendiri.

## Layanan HTTP untuk backend (`server.py`)

Backend Node.js memanggil chatbot lewat HTTP, sama seperti memanggil API intent AE-1:

```
pip install -r requirements.txt
cp .env.example .env      # isi SERVICE_KEY, CHATBOT_KEY, GEMINI_API_KEY
python server.py          # http://127.0.0.1:8001, Swagger di http://127.0.0.1:8001/docs
```

| Endpoint | Kunci | Isi |
|---|---|---|
| `GET /health` | tidak | Status layanan, model intent (`model_ae1`/`keyword`), Gemini, koneksi ke backend |
| `POST /chatbot/balas` | `X-Chatbot-Key` | Satu pesan pelanggan masuk, balasan Clovie + `state` + `events` keluar |

Kontrak lengkap, contoh JSON, dan contoh kode Node.js ada di [DOKUMENTASI.md bagian 3](DOKUMENTASI.md#3-kontrak-modul-dibaca-semua).

## Pemakaian sebagai library Python

`server.py` merakit komponen dengan cara berikut:

```python
import os

from clovervet_ai.config import AISettings
from clovervet_ai.engine import ChatbotAI
from clovervet_ai.intents import build_classifier
from clovervet_ai.knowledge import KnowledgeBase
from clovervet_ai.llm import build_llm
from clovervet_ai.ports import HttpBookingPort

cfg = AISettings.from_env()          # GEMINI_API_KEY, GEMINI_MODEL, INTENT_THRESHOLD, CATALOG_TTL_S, QUICK_REPLIES
port = HttpBookingPort(os.environ["BACKEND_URL"], os.environ["SERVICE_KEY"])   # API backend Alda
bot = ChatbotAI(
    classifier=build_classifier("models/best_model.joblib"),     # model AE-1 (Hanna)
    llm=build_llm(cfg.gemini_api_key, cfg.gemini_model, cfg.gemini_timeout_s),
    kb=KnowledgeBase.from_backend(port, ttl_s=cfg.catalog_ttl_s),  # info klinik + katalog dari database
    booking=port,
    settings=cfg,
)
result = bot.handle(pesan, state_dari_db, channel="whatsapp", sender_phone="6281...", message_id=id_pesan)
# simpan result.state, kirim result.bubbles satu per satu (atau result.reply utuh), proses result.events
```

## Persona Clovie

Bot membalas sebagai **Clovie**, dengan gaya dan aturan percakapan yang sama dengan agen Clovie di
AI-Sales-Agent (`prompts/system.md`). Bedanya, setiap pesan tetap masuk router intent AE-1 dulu, lalu
dibalas dari template di `clovervet_ai/messages.py`, bukan ditulis bebas oleh Gemini.

- Gaya: seperti admin klinik di WhatsApp, pakai "saya" dan "kak", kata santai (buat, kalo, udah, aja),
  emoji secukupnya, tanpa markdown. Satu pertanyaan per balasan, diletakkan di akhir.
- Bubble: `result.reply` memakai baris kosong (`\n\n`) sebagai pemisah bubble. `result.bubbles`
  sudah memecahnya, jadi FS bisa mengirim tiap bubble sebagai pesan WhatsApp terpisah (idealnya
  dengan indikator "sedang mengetik").
- Tanpa tombol: pilihan ditulis di kalimat, dan `result.quick_replies` kosong. Set `QUICK_REPLIES=1`
  kalau frontend ingin tetap menampilkan tombol.
- Aturan Clovie yang diterapkan: sapaan tidak diulang, nama pelanggan hanya muncul di recap, jam
  ditulis natural ("jam setengah 2 siang"), saran ke dokter tidak diulang, penutup tidak selalu
  menawarkan booking, "pikir-pikir"/"mahal" dibujuk sekali lalu dilepas, berduka tanpa promosi,
  komplain diteruskan ke admin, diskon dari dokter tidak dikoreksi, dan balasan positif apa pun
  setelah recap (mis. "udah bener kak makasih") dianggap konfirmasi.
- Keluhan setelah tindakan di klinik ("habis vaksin kok lemas", "jahitan steril basah") ditawari
  kontrol pasca tindakan gratis, bukan konsultasi berbayar. Catatan "Kontrol pasca tindakan (gratis)"
  beserta keluhannya ikut masuk ke booking. Booking steril dan scaling ditutup dengan pengingat puasa.
  Datanya ada di `clinic_info.json` (`syarat_tindakan`, `pengingat_puasa`, `kontrol_pasca_tindakan`,
  `kontrol_pasca_tindakan_hari`) dan masih perlu konfirmasi PIC.
- Balasan tidak menyuruh pelanggan chat nomor WhatsApp admin (pelanggan sudah chat di nomor itu). Handover
  memberi tahu bahwa admin akan membalas di chat yang sama. Info yang tidak ada di data (harga diskon,
  pertanyaan di luar data) langsung diteruskan ke admin sesuai aturan handover Clovie.

## Konsultasi singkat (Gemini)

Keluhan kesehatan ("kucingku muntah 2 kali tadi pagi") dan lanjutan ceritanya dijawab Gemini
(`prompts.CONSULT_SYSTEM`, skema `ConsultAnswer`) dengan penjelasan umum yang menenangkan, lalu ditutup
dengan tawaran pemeriksaan. **Isinya berasal dari pengetahuan umum Gemini, bukan data klinik**, jadi
menyimpang dari aturan "Gemini hanya menjawab dari data terverifikasi". Ini keputusan sadar tim; isinya
sebaiknya ditinjau dokter klinik lewat contoh percakapan sebelum dipakai pelanggan.

Pengaman:
- Prompt melarang diagnosis pasti, nama obat/merek/dosis, tindakan medis di rumah, puasa atau ganti pakan,
  dan janji sembuh. Saran ke dokter, empati, dan tawaran booking ditambahkan engine, bukan Gemini.
- Jawaban yang tetap menyebut obat atau takaran (`_UNSAFE_CONSULT_RX` di engine) dibuang dan diganti template.
  Pertanyaan obat/dosis tidak dikirim ke Gemini sama sekali.
- Gemini menilai urgensi: `darurat` masuk alur darurat (handover), `segera` menambah satu peringatan
  "sebaiknya dibawa hari ini" (sekali saja per percakapan).
- Data pribadi disamarkan seperti pada FAQ. Riwayat cerita yang dikirim hanya pesan pelanggan, maks. 400 karakter
  (`consult_context` di state).
- Gemini mati: kembali ke template medis lama.
- Tebakan darurat model AE-1 dibagi tiga. Skor darurat asli dan keluhan ringan saling tumpang tindih
  ("digigit ular" 0,24, "ga bisa berdiri" 0,29, tapi "bulunya kusam" 0,25 dan "buruk rupa" 0,20):
  - skor >= 0,35 (`emergency_threshold_consult`): langsung darurat;
  - skor 0,20 sampai 0,35, Gemini aktif: masuk konsultasi dan Gemini menilai urgensinya. Kalau Gemini gagal
    menjawab, tetap dianggap darurat (fail-safe);
  - Gemini mati: darurat mulai 0,20, seperti sebelumnya.
  Aturan kata kunci darurat (kejang, muntah darah, racun, digigit ular, ga bisa berdiri, ngos-ngosan, gusi
  pucat, dll) berlaku di skor berapa pun.
- Satu aturan yang sengaja berbeda: Clovie tidak mengaku manusia. Kalau ditanya "ini bot?", Clovie
  menjawab jujur bahwa ia asisten otomatis dan menawarkan admin.

Buat `ChatbotAI` baru untuk setiap pesan (objek ini menyimpan data sementara pesan yang sedang
diproses); classifier, llm, kb, dan booking port dibuat sekali dan dipakai bersama. Kontrak lengkap
ada di dokumen "Kontrak Integrasi Chatbot Clover Vet (AE-2)" dan bagian 9 notebook.

## Katalog layanan dan harga

Katalog diambil dari database backend (tabel PostgreSQL `harga_layanan`) lewat
`GET /api/chatbot/layanan` dengan header `X-Service-Key`; chatbot tidak membaca database langsung
dan tidak ada lagi file `katalog_layanan.json`.

- Cache: backend dipanggil paling banyak sekali per `CATALOG_TTL_S` detik (bawaan 600 = 10 menit).
- Backend gagal saat pertama memuat: katalog kosong, peringatan di log, pertanyaan harga dijawab
  "daftar harga belum bisa disampaikan" dan diarahkan ke admin; dicoba lagi paling cepat 60 detik
  kemudian. Backend gagal saat refresh: tetap memakai katalog terakhir.
- Harga yang dipakai adalah `harga` di database (harga promo bila ada; harga normal dan syarat promo
  masuk keterangan), diformat `Rp315.000` plus satuan (`Rp65.000 per malam`); harga 0 = "Gratis".
- Baris `status = perlu_konfirmasi` tidak menampilkan harga (diarahkan ke admin). Layanan nonaktif
  sudah disaring backend dan disaring lagi di chatbot bila kolom `aktif`/`is_active` ikut dikirim.
- Aturan "harga hanya dari katalog" tetap: Gemini hanya melihat katalog ini (`prompt_context()`),
  dan `price_lookup()` menjawab harga tanpa Gemini dari katalog yang sama.
- `harga`/`harga_normal` diterima sebagai integer (backend sekarang `harga::integer`) maupun string angka
  (backend versi lama). Baris kembar (kategori, nama, harga, keterangan sama) dibuang, untuk berjaga-jaga
  bila tabel di-seed dua kali.

## Layanan booking dan aturan dari backend (`GET /api/config`)

Sejak revisi backend Alda 25 Nov 2026 (commit `44ceb7e`), `GET /api/config` mengirim aturan booking
(`jam_buka`, `slot_terakhir`, `durasi_slot_menit`, `batas_minimal_jam`, `batas_maksimal_hari`) dan
daftar layanan booking yang aktif (`layanan: [{kode, nama, jalur}]`, dari tabel `layanan`).

- `KnowledgeBase.from_backend(port)` membaca daftar layanan aktif dan membatasi keperluan yang ditawarkan
  ke yang aktif di backend (`limit_bookable`). Saat ini `cek_laboratorium` dan `dental_scaling` nonaktif:
  tidak ditawarkan, dan permintaannya langsung diteruskan ke admin sejak pesan pertama (dulu baru ditolak
  backend setelah semua data booking terkumpul).
- Aturan booking: `BookingRules.from_backend(port.fetch_config())`. FS sebaiknya memakainya saat membuat
  `AISettings`, mis. `replace(cfg, rules=BookingRules.from_backend(port.fetch_config(), cfg.rules))`,
  supaya validasi tanggal/jam chatbot selalu sama dengan backend. `cli.py` sudah melakukannya.
- Pemetaan keperluan chatbot ke kode layanan backend ada di `ports.DEFAULT_SERVICE_MAP` dan sama dengan
  tabel `layanan` (`cek_lab` -> `cek_laboratorium`, `steril` -> `sterilisasi`,
  `vaksinasi_pengobatan` -> `pemeriksaan_pengobatan`, atau `vaksinasi` bila pelanggan menyebut vaksin).
- Backend versi lama (tanpa `/api/config`, respons 404): semua keperluan dari `clinic_info.json` dipakai dan
  aturan booking memakai nilai bawaan di `config.py`, yang saat ini sama dengan `backend/src/config/aturan.js`.

## Struktur

| File | Isi |
|---|---|
| `engine.py` | Alur percakapan: routing, multi-intent, booking offer, interupsi, booking, handover |
| `intents.py` | Router intent (model AE-1 + aturan darurat + aturan kata kunci sebagai cadangan dan pendapat kedua) |
| `preprocessing.py` | Preprocessing AE-1, disalin persis dari notebook training |
| `llm.py`, `prompts.py`, `schemas.py` | Klien Gemini, system prompt, skema structured output |
| `knowledge.py`, `data/clinic_info.json` | Info klinik, 10 keperluan booking (sama dengan data booking), katalog layanan dari database backend (cache TTL), pencarian harga tanpa Gemini |
| `models/best_model.joblib` | Model intent asli AE-1 (TF-IDF + LinearSVC, scikit-learn 1.6.1) |
| `masking.py` | Penyamaran nama dan nomor HP sebelum dikirim ke Gemini |
| `parsers.py` | Parser jawaban slot (nama, nomor, tanggal, jam, jenis hewan) |
| `ports.py` | `HttpBookingPort` (API backend Alda: availability, bookings, layanan, config) + `MockBookingPort` |
| `state.py`, `messages.py` | Conversation state, template balasan |
| `evaluation.py` | Set evaluasi prompt Gemini (ekstraksi + grounding FAQ) |
| `envfile.py` | Pembaca `.env` untuk `cli.py` dan `server.py` |
| `server.py` (di luar `clovervet_ai/`) | Layanan HTTP untuk backend (lihat di atas) |
| `cli.py` (di luar `clovervet_ai/`) | Mencoba chatbot di terminal (lihat di bawah) |

## Mencoba di terminal (`cli.py`)

```
python cli.py        # backend Node.js harus menyala; ketik 'exit' untuk keluar
```

Satu mode, tanpa opsi, seperti `cli.py` di AI-Sales-Agent. Konfigurasi dari `.env`
(`BACKEND_URL`, `SERVICE_KEY`, `GEMINI_API_KEY`; Gemini kosong = mode terpandu).

**CLI tidak menulis apa pun ke database.**

| Data | Disimpan di | Hilang saat CLI ditutup? |
|---|---|---|
| Riwayat chat (`Session.history`) dan conversation state (`Session.state`) | memori Python | Ya |
| Booking (`MemoryBookingPort.bookings`, kode `CLI-0001` dst.) | memori Python | Ya |

- Backend hanya **dibaca**: katalog layanan dan harga (`GET /api/chatbot/layanan`) serta ketersediaan slot
  (`GET /api/availability`), supaya jawaban dan jadwal sesuai data di PostgreSQL. Tidak ada
  `POST /api/bookings` maupun `POST /api/chatbot/pesan`.
- Slot yang dibooking di CLI ikut dianggap penuh selama program berjalan; booking ganda ditolak.
- Pelanggan memakai nomor dummy `6281234567890` di saluran WhatsApp, seperti `DUMMY_PHONE` di
  AI-Sales-Agent, jadi nomor HP tidak ditanyakan.
- Handover ditandai `⚠ [HANDOVER ke admin: ...]`; setelah itu chatbot diam sampai pelanggan mengetik `menu`.

## Uji

```
pip install -r requirements.txt
python -m pytest -q -p no:warnings tests
```

227 uji. Setiap skenario percakapan (U-01–U-08, multi-intent, interupsi, masking, validasi jadwal,
harga dari katalog, darurat) dijalankan dua kali: dengan model asli AE-1 dan dengan baseline kata
kunci. `test_http_port.py` menguji `HttpBookingPort` lewat HTTP ke server tiruan yang meniru API Alda,
termasuk katalog layanan (format, layanan nonaktif, cache TTL, backend mati, refresh gagal).
`test_server.py` menguji layanan HTTP seperti dipanggil backend: kunci, validasi, state bolak-balik lewat
JSON, booking sampai `POST /api/bookings`, kirim ulang tanpa booking ganda, dan error 500.
Uji memakai Gemini tiruan; evaluasi dengan Gemini asli ada di bagian 8 notebook.
`data/intent_dataset.csv` (100 baris dari dokumen spesifikasi) hanya dipakai untuk menguji jalur
kode integrasi model, bukan untuk mengukur akurasi model AE-1.
