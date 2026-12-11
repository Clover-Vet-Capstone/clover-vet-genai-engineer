# Intent Classification Model – Clover Vet

## 1. Project Overview

### Latar Belakang

Pengguna dapat menyampaikan berbagai kebutuhan kepada klinik melalui chatbot, mulai dari pertanyaan sederhana, permintaan booking, pertanyaan mengenai layanan, hingga permintaan untuk berbicara dengan admin. Setiap pesan memiliki maksud dan kebutuhan penanganan yang berbeda.

Oleh karena itu, diperlukan sistem yang mampu mengenali intent atau maksud pengguna secara otomatis agar chatbot dapat menentukan alur penanganan pesan yang sesuai.

**Intent Classification** dikembangkan untuk mengidentifikasi kategori pesan pengguna dan menjadi salah satu komponen pengarah (*router*) respons pada chatbot Clover Vet.

### Tujuan

Model Intent Classification dikembangkan untuk mengenali maksud atau tujuan dari pesan yang dikirimkan pengguna melalui chatbot Clover Vet.

Hasil klasifikasi digunakan sebagai dasar untuk mengarahkan pesan ke alur chatbot yang sesuai, seperti:
- Proses booking layanan klinik.
- Pemberian informasi mengenai layanan klinik.
- Pemberian informasi harga atau tarif layanan.
- Pemberian informasi jam operasional dan lokasi klinik.
- Penanganan kondisi darurat.
- Penanganan permintaan bantuan atau pengalihan ke admin.

### Daftar Kelas Intent

Model menggunakan delapan kategori intent untuk mengklasifikasikan pesan pengguna, yaitu:

| No. | Intent | Deskripsi |
|---|---|---|
| 1 | `sapaan` | Pesan sapaan, salam, atau ungkapan terima kasih. |
| 2 | `booking` | Pesan yang secara eksplisit menunjukkan keinginan untuk melakukan atau mengelola booking layanan klinik. |
| 3 | `tanya_layanan` | Pertanyaan mengenai layanan, fasilitas, prosedur, atau informasi pelayanan klinik. |
| 4 | `tanya_jam_lokasi` | Pertanyaan mengenai jam operasional, alamat, dan lokasi klinik. |
| 5 | `tanya_harga` | Pertanyaan mengenai harga, tarif, atau biaya layanan klinik. |
| 6 | `darurat` | Pesan yang menunjukkan kondisi hewan yang membutuhkan penanganan segera. |
| 7 | `minta_admin` | Permintaan untuk berbicara atau dihubungkan dengan admin atau petugas klinik. |
| 8 | `di_luar_konteks` | Pesan yang tidak berkaitan dengan layanan atau informasi Clover Vet. |

---

## 2. Data Sources

### Sumber Dataset

Dataset yang digunakan dalam pengembangan model Intent Classification berasal dari dua sumber, yaitu data percakapan asli customer Clover Vet dan data sintetis yang dikembangkan berdasarkan pola percakapan tersebut.

| No. | Sumber Data | Jenis Data | Jumlah Data | Keterangan |
|---|---|---|---:|---|
| 1 | Percakapan asli customer Clover Vet | Data asli | 91 | Data percakapan customer yang telah melalui proses pelabelan intent secara manual. |
| 2 | Dataset sintetis | Data sintetis | 713 | Data yang dibuat berdasarkan dataset percakapan asli customer Clover Vet untuk memperkaya variasi pesan pada setiap kategori intent. |
| | **Total** | | **804** | |

### Referensi dan Sumber Daya

Berikut merupakan library dan framework yang digunakan dalam proses pengembangan, implementasi, dan pengujian model.

| No. | Sumber | Keterangan | Link |
|---|---|---|---|
| 1 | Dataset Internal | Data percakapan asli customer Clover Vet dan dataset sintetis yang dikembangkan berdasarkan data tersebut. | Tidak tersedia (data internal). |
| 2 | FastAPI | Framework untuk menyediakan layanan prediksi model melalui REST API sebagai alternatif implementasi. | [Dokumentasi FastAPI](https://fastapi.tiangolo.com/) |
| 3 | Uvicorn | ASGI server untuk menjalankan aplikasi FastAPI. | [Dokumentasi Uvicorn](https://www.uvicorn.org/) |
| 4 | Scikit-learn | Library untuk preprocessing, ekstraksi fitur, pelatihan, dan prediksi model machine learning. | [Dokumentasi Scikit-learn](https://scikit-learn.org/stable/) |
| 5 | Joblib | Library untuk menyimpan dan memuat model machine learning. | [Dokumentasi Joblib](https://joblib.readthedocs.io/) |
| 6 | Pandas | Library untuk membaca, mengolah, dan memanipulasi dataset. | [Dokumentasi Pandas](https://pandas.pydata.org/docs/) |
| 7 | Pytest | Framework untuk menjalankan pengujian otomatis pada kode. | [Dokumentasi Pytest](https://docs.pytest.org/) |
| 8 | HTTPX | Library untuk melakukan pengujian komunikasi HTTP dan request ke endpoint API. | [Dokumentasi HTTPX](https://www.python-httpx.org/) |

**Catatan Implementasi:**

Model utama dijalankan secara lokal oleh chatbot menggunakan Scikit-learn dan Joblib. Selain itu, repository ini menyediakan implementasi FastAPI sebagai alternatif agar model dapat diakses dan diuji melalui endpoint prediksi oleh pihak lain.

---

## 3. Dataset Exploration and Preprocessing

### Dataset Overview

Dataset yang digunakan dalam pengembangan model Intent Classification disimpan dalam format CSV dan terdiri dari dua versi, yaitu dataset sebelum proses *wrangling* dan preprocessing serta dataset setelah proses tersebut.

| Keterangan | Nama File | Format |
|---|---|---|
| Dataset sebelum preprocessing | `dataset_intent_clover_vet.csv` | CSV |
| Dataset setelah preprocessing | `dataset_intent_clover_vet_clean.csv` | CSV |

Dataset terdiri dari **804 record** yang berasal dari percakapan asli customer Clover Vet dan data sintetis, dengan rincian sebagai berikut:

| Keterangan | Jumlah Data |
|---|---:|
| Data asli (`real_customer_chat`) | 91 |
| Data sintetis (`synthetic_generated`) | 713 |
| **Total** | **804** |

Dataset memiliki lima kolom utama:

| Kolom | Deskripsi |
|---|---|
| `text` | Pesan atau teks percakapan yang akan diklasifikasikan oleh model. |
| `intent` | Label kategori intent yang menjadi target klasifikasi model. |
| `scenario` | Skenario atau konteks yang menggambarkan maksud pesan. |
| `variation_type` | Jenis variasi pesan, seperti formal, informal, atau short message. |
| `source_type` | Informasi mengenai sumber data, yaitu percakapan asli customer atau data sintetis. |

### Distribusi Data per Kelas

Pemeriksaan distribusi data dilakukan untuk mengetahui jumlah data pada setiap kelas intent serta membandingkan proporsi data asli dan data sintetis.

Berikut distribusi dataset berdasarkan kategori intent dan sumber datanya:

| Label Intent | Data Asli | Data Sintetis | Total |
|---|---:|---:|---:|
| `booking` | 15 | 89 | 104 |
| `darurat` | 0 | 89 | 89 |
| `di_luar_konteks` | 13 | 89 | 102 |
| `minta_admin` | 14 | 89 | 103 |
| `sapaan` | 12 | 89 | 101 |
| `tanya_harga` | 15 | 89 | 104 |
| `tanya_jam_lokasi` | 2 | 90 | 92 |
| `tanya_layanan` | 20 | 89 | 109 |
| **Total** | **91** | **713** | **804** |

### Pemeriksaan Keseimbangan Dataset

Pemeriksaan keseimbangan dataset dilakukan dengan membandingkan jumlah data pada setiap kelas intent, baik berdasarkan keseluruhan dataset maupun berdasarkan sumber datanya.

Berdasarkan hasil pemeriksaan, distribusi jumlah data pada keseluruhan kelas intent berada dalam rentang 89–109 record. Hal ini menunjukkan bahwa dataset akhir memiliki distribusi kelas yang relatif seimbang.

Namun, distribusi data asli customer Clover Vet belum merata. Beberapa kelas memiliki jumlah data asli yang terbatas, bahkan kelas `darurat` belum memiliki data asli.

Untuk memperkaya variasi data dan membantu pemerataan jumlah data pada setiap kelas, ditambahkan data sintetis sebanyak 713 record yang dikembangkan berdasarkan pola percakapan asli customer Clover Vet.

Penambahan data sintetis tersebut menghasilkan dataset akhir dengan jumlah data yang relatif seimbang pada seluruh kelas intent.

### Data Wrangling

Sebelum dilakukan preprocessing, dataset melalui tahap *wrangling* untuk memeriksa kualitas dan struktur data.

Tahapan yang dilakukan meliputi:

1. **Pemeriksaan Struktur Dataset:** Memeriksa struktur kolom dan format dataset untuk memastikan kesesuaiannya dengan kebutuhan pengembangan model.
2. **Pemeriksaan Distribusi Intent:** Memeriksa jumlah data pada setiap kategori intent.
3. **Pemeriksaan Sumber Data:** Memeriksa distribusi data berdasarkan sumber, yaitu data asli customer dan data sintetis.
4. **Pemeriksaan Duplikasi:** Mengidentifikasi data yang memiliki isi duplikat. Data duplikat ditemukan dan ditangani dengan menghapus data yang berulang.
5. **Pemeriksaan Missing Value:** Memeriksa keberadaan nilai kosong pada dataset. Tidak ditemukan missing value yang memerlukan penanganan.

### Data Preprocessing

Tahap preprocessing dilakukan untuk menyeragamkan format teks sebelum digunakan dalam proses pelatihan model.

Proses preprocessing meliputi:

1. **Lowercase:** Mengubah seluruh huruf menjadi huruf kecil.
2. **Whitespace Trimming:** Menghapus spasi yang terdapat di awal dan akhir teks.
3. **Whitespace Normalization:** Mengubah spasi berlebih menjadi satu spasi.

Pada proses cleaning ini, tanda baca, emoji, dan kata informal tetap dipertahankan untuk menjaga karakteristik pesan pengguna dalam percakapan sehari-hari.

Hasil dari tahapan *wrangling* dan preprocessing disimpan dalam file `dataset_intent_clover_vet_clean.csv` untuk digunakan pada tahap pengembangan model.

---

## 4. Model Development

### 4.1 Data Splitting

Sebelum proses pelatihan model, dataset dibagi menjadi tiga subset, yaitu training, validation, dan testing. Pembagian dilakukan menggunakan metode `train_test_split` dengan teknik stratifikasi (`stratify`) untuk mempertahankan proporsi distribusi kelas intent pada setiap subset.

Pembagian dataset menggunakan rasio 70:15:15 dengan `random_state=42` agar proses pembagian data dapat direproduksi.

| Dataset | Persentase |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Testing | 15% |
| **Total** | **100%** |

Setiap subset memiliki fungsi:
- **Training Set:** digunakan untuk melatih model.
- **Validation Set:** digunakan untuk mengevaluasi model selama eksperimen dan membantu menentukan konfigurasi terbaik.
- **Testing Set:** digunakan untuk mengukur performa akhir model menggunakan data yang tidak terlibat dalam proses pelatihan maupun pemilihan konfigurasi.

**Konfigurasi Data Splitting:**

| Parameter | Value |
|---|---|
| Splitting Method | `train_test_split` |
| Stratification | `stratify=y` |
| Random State | `42` |
| Training Ratio | `70%` |
| Validation Ratio | `15%` |
| Testing Ratio | `15%` |

### 4.2 Model and Hyperparameter Tuning

Pada tahap pengembangan model, digunakan dua algoritma klasifikasi teks sebagai pembanding, yaitu **Logistic Regression** dan **Linear Support Vector Classification (Linear SVC)**. Kedua model menggunakan TF-IDF Vectorizer untuk mengubah teks menjadi representasi numerik sebelum proses klasifikasi.

#### Baseline Model

Pengujian awal dilakukan menggunakan konfigurasi baseline yang sama pada TF-IDF Vectorizer untuk kedua model.

**Konfigurasi TF-IDF:**

| Parameter | Value |
|---|---|
| `lowercase` | `False` |
| `ngram_range` | `(1, 2)` |
| `min_df` | `1` |
| `max_df` | `0.95` |
| `sublinear_tf` | `True` |

**Konfigurasi Classifier:**

| Parameter | Logistic Regression | Linear SVC |
|---|---|---|
| `max_iter` | `2000` | - |
| `C` | - | `1.0` |
| `class_weight` | `None` | `None` |
| `random_state` | `42` | `42` |

Hasil evaluasi baseline:

| Model | Accuracy | Macro Precision | Macro Recall | Macro F1 |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.839623 | 0.855193 | 0.837912 | 0.839171 |
| Linear SVC | 0.830189 | 0.840775 | 0.828297 | 0.827745 |

Berdasarkan hasil baseline, Logistic Regression memperoleh nilai Accuracy dan Macro F1 yang lebih tinggi dibandingkan Linear SVC.

#### Hyperparameter Tuning menggunakan Grid Search

Setelah pengujian baseline, dilakukan hyperparameter tuning menggunakan `GridSearchCV` untuk mencari kombinasi parameter terbaik pada masing-masing model.

Parameter yang diuji meliputi:

| Parameter | Kandidat Nilai |
|---|---|
| `ngram_range` | `(1, 1)`, `(1, 2)` |
| `min_df` | `1`, `2` |
| `max_df` | `0.90`, `0.95`, `1.0` |
| `C` | `0.1`, `1.0`, `10.0` |
| `class_weight` | `None`, `balanced` |

Proses pencarian parameter menggunakan konfigurasi berikut:
- **Search Method:** `GridSearchCV`
- **Cross-Validation:** `StratifiedKFold`
- **Number of Splits:** `5`
- **Shuffle:** `True`
- **Random State:** `42`
- **Scoring:** `f1_macro`
- **Parameter Combinations:** 72 kombinasi untuk setiap model.

Pencarian parameter dilakukan hanya menggunakan training set (`X_train` dan `y_train`). Macro F1 digunakan sebagai metrik utama agar performa model terhadap setiap kelas intent dapat dipertimbangkan secara seimbang.

**Hasil Hyperparameter Tuning:**

| Parameter | Logistic Regression | Linear SVC |
|---|---|---|
| `C` | `10.0` | `10.0` |
| `class_weight` | `None` | `None` |
| `max_df` | `0.90` | `0.90` |
| `min_df` | `1` | `1` |
| `ngram_range` | `(1, 2)` | `(1, 2)` |
| **Best Cross-Validation Macro F1** | **0.832225** | **0.840958** |

Hasil tuning menunjukkan bahwa kedua model memperoleh kombinasi parameter terbaik yang sama. Namun, Linear SVC menghasilkan nilai Cross-Validation Macro F1 sebesar 0.840958, lebih tinggi dibandingkan Logistic Regression sebesar 0.832225.

### 4.3 Model Selection

Setelah proses hyperparameter tuning, kedua model dievaluasi kembali menggunakan validation set untuk membandingkan performanya berdasarkan Accuracy, Macro Precision, Macro Recall, dan Macro F1.

**Hasil Evaluasi Model Setelah Tuning:**

| Model | Accuracy | Macro Precision | Macro Recall | Macro F1 |
|---|---:|---:|---:|---:|
| Tuned Linear SVC | 0.850000 | 0.857969 | 0.852307 | **0.850966** |
| Tuned Logistic Regression | 0.850000 | **0.860859** | 0.851786 | 0.850902 |

Berdasarkan hasil evaluasi, kedua model memperoleh Accuracy yang sama, yaitu 0.85. Logistic Regression menghasilkan Macro Precision sedikit lebih tinggi, sedangkan Linear SVC memperoleh Macro Recall dan Macro F1 sedikit lebih tinggi.

Dengan mempertimbangkan Macro F1 sebagai metrik utama dalam pemilihan model, **Linear SVC dipilih sebagai model terbaik** karena memperoleh nilai Macro F1 tertinggi, yaitu 0.850966.

Model terpilih selanjutnya digunakan untuk tahap evaluasi akhir dan integrasi dengan chatbot Clover Vet.

---

## 5. Model Evaluation

### 5.1 Final Model Configuration

Berdasarkan hasil pemilihan model pada tahap sebelumnya, **Linear SVC** dipilih sebagai model akhir karena memperoleh nilai Macro F1 tertinggi pada validation set.

Model akhir menggunakan kombinasi TF-IDF Vectorizer dan Linear SVC dengan konfigurasi berikut:

| Komponen | Parameter | Value |
|---|---|---|
| TF-IDF | `lowercase` | `False` |
| TF-IDF | `ngram_range` | `(1, 2)` |
| TF-IDF | `min_df` | `1` |
| TF-IDF | `max_df` | `0.90` |
| TF-IDF | `sublinear_tf` | `True` |
| Linear SVC | `C` | `10.0` |
| Linear SVC | `class_weight` | `None` |
| Linear SVC | `random_state` | `42` |

Model yang telah dipilih dan disimpan menggunakan format Joblib dengan nama file:

`best_model.joblib`

### 5.2 Evaluation Metrics

Evaluasi akhir dilakukan menggunakan test set yang terdiri dari 121 data. Pengujian ini bertujuan untuk mengukur kemampuan model dalam mengklasifikasikan intent pada data yang tidak digunakan selama proses training dan pemilihan konfigurasi model.

**Hasil Evaluasi Keseluruhan:**

| Metric | Score |
|---|---:|
| Accuracy | **0.82** |
| Macro Precision | **0.83** |
| Macro Recall | **0.83** |
| Macro F1 | **0.82** |

**Classification Report per Intent:**

| Intent | Precision | Recall | F1-Score | Support |
|---|---:|---:|---:|---:|
| `sapaan` | 0.93 | 0.87 | 0.90 | 15 |
| `booking` | 0.81 | 0.81 | 0.81 | 16 |
| `tanya_layanan` | 0.67 | 0.71 | 0.69 | 17 |
| `tanya_jam_lokasi` | 0.81 | 1.00 | 0.90 | 13 |
| `tanya_harga` | 0.74 | 0.88 | 0.80 | 16 |
| `darurat` | 1.00 | 1.00 | 1.00 | 13 |
| `minta_admin` | 0.86 | 0.75 | 0.80 | 16 |
| `di_luar_konteks` | 0.82 | 0.60 | 0.69 | 15 |
| **Macro Average** | **0.83** | **0.83** | **0.82** | **121** |
| **Weighted Average** | **0.82** | **0.82** | **0.82** | **121** |

Berdasarkan hasil evaluasi, model memperoleh Accuracy sebesar 0.82 dan Macro F1 sebesar 0.82. Hasil ini menunjukkan bahwa model mampu mengenali delapan kategori intent dengan performa yang cukup baik, meskipun masih terdapat perbedaan performa antar kelas.

Beberapa temuan dari evaluasi:
- Intent `darurat` memperoleh hasil terbaik dengan Precision, Recall, dan F1-Score sebesar 1.00.
- Intent `sapaan` dan `tanya_jam_lokasi` memperoleh F1-Score sebesar 0.90.
- Intent `tanya_layanan` dan `di_luar_konteks` memperoleh F1-Score terendah, yaitu 0.69. Kedua kelas ini menjadi area yang perlu diperhatikan untuk pengembangan model selanjutnya.

### 5.3 Confusion Matrix

Confusion Matrix digunakan untuk melihat perbandingan antara label intent aktual dan label intent hasil prediksi model pada test set. Baris menunjukkan label aktual (*Actual Label*), sedangkan kolom menunjukkan label hasil prediksi (*Predicted Label*).

**Confusion Matrix – Final Test:**

| Actual \ Predicted | sapaan | booking | tanya_layanan | tanya_jam_lokasi | tanya_harga | darurat | minta_admin | di_luar_konteks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sapaan | 13 | 0 | 1 | 0 | 0 | 0 | 1 | 0 |
| booking | 0 | 13 | 1 | 1 | 1 | 0 | 0 | 0 |
| tanya_layanan | 0 | 0 | 12 | 2 | 2 | 0 | 0 | 1 |
| tanya_jam_lokasi | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| tanya_harga | 0 | 2 | 0 | 0 | 14 | 0 | 0 | 0 |
| darurat | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 0 |
| minta_admin | 1 | 1 | 1 | 0 | 0 | 0 | 12 | 1 |
| di_luar_konteks | 0 | 0 | 3 | 0 | 2 | 0 | 1 | 9 |

Dari total 121 data test, sebanyak 99 data berhasil diklasifikasikan dengan benar, sedangkan 22 data lainnya mengalami kesalahan klasifikasi.

### 5.4 Error Analysis

Berdasarkan hasil Confusion Matrix, terdapat beberapa pola kesalahan klasifikasi yang dapat menjadi perhatian:

1. **Intent `di_luar_konteks`**
   - Dari 15 data, hanya 9 yang berhasil diklasifikasikan dengan benar.
   - Sebanyak 3 data diprediksi sebagai `tanya_layanan`, 2 sebagai `tanya_harga`, dan 1 sebagai `minta_admin`.
   - Hal ini menunjukkan bahwa beberapa pesan di luar konteks memiliki kemiripan karakteristik dengan pertanyaan mengenai layanan atau harga klinik.

2. **Intent `tanya_layanan`**
   - Dari 17 data, sebanyak 12 berhasil diklasifikasikan dengan benar.
   - Kesalahan prediksi terjadi pada `tanya_jam_lokasi` sebanyak 2 data, `tanya_harga` sebanyak 2 data, dan `di_luar_konteks` sebanyak 1 data.
   - Hal ini menunjukkan adanya kemiripan antara pertanyaan umum mengenai layanan dengan pertanyaan yang lebih spesifik mengenai jam operasional maupun harga.

3. **Intent `minta_admin`**
   - Dari 16 data, sebanyak 12 berhasil diklasifikasikan dengan benar.
   - Masing-masing 1 data salah diprediksi sebagai `sapaan`, `booking`, `tanya_layanan`, dan `di_luar_konteks`.

4. **Intent `tanya_harga` dan `booking`**
   - Terdapat 2 data aktual `tanya_harga` yang diprediksi sebagai `booking`.
   - Hal ini menunjukkan adanya kemungkinan kemiripan antara pesan yang menanyakan harga layanan dan pesan yang memiliki maksud melakukan booking.

Di sisi lain, intent `darurat` dan `tanya_jam_lokasi` berhasil diklasifikasikan dengan benar pada seluruh data test.

**Kesimpulan Evaluasi**

Model Tuned Linear SVC memperoleh Accuracy sebesar 0.82 dan Macro F1 sebesar 0.82 pada test set. Model menunjukkan performa yang baik pada beberapa kelas, terutama `darurat` dan `tanya_jam_lokasi`. Namun, klasifikasi `di_luar_konteks` dan `tanya_layanan` masih perlu ditingkatkan karena memiliki nilai F1-Score terendah, yaitu 0.69.

Hasil evaluasi ini dapat menjadi dasar untuk pengembangan dataset dan peningkatan model pada tahap berikutnya.

---

## 6. Model Deployment and Integration

### 6.1 Model Saving and Loading

Model terbaik disimpan menggunakan `joblib.dump()` dalam format Joblib dengan nama file `best_model.joblib`.

Model disimpan dalam bentuk Pipeline yang mencakup dua komponen utama:
- **TF-IDF Vectorizer:** mengubah pesan teks menjadi representasi numerik.
- **Linear SVC:** melakukan klasifikasi berdasarkan representasi teks yang dihasilkan TF-IDF.

Dengan menyimpan kedua komponen dalam satu Pipeline, proses preprocessing teks dan klasifikasi dapat digunakan kembali ketika model dimuat.

### 6.2 Model Integration with Chatbot

Model diintegrasikan dengan chatbot Clover Vet melalui file `intents.py` menggunakan class `SklearnIntentClassifier`.

Pada integrasi ini, model dimuat secara lokal menggunakan Joblib, kemudian digunakan untuk memprediksi pesan yang dikirimkan oleh pengguna. Dengan demikian, proses klasifikasi tidak bergantung pada pemanggilan endpoint FastAPI.

Hasil prediksi yang digunakan dalam proses chatbot mencakup:
- **Intent:** kategori pesan yang diprediksi.
- **Decision Score:** nilai skor prediksi untuk setiap kelas intent.
- **Prediction Information:** informasi tambahan terkait hasil prediksi, termasuk status penerimaan prediksi dan kebutuhan fallback.

Hasil klasifikasi tersebut digunakan sebagai salah satu dasar untuk menentukan alur penanganan pesan pengguna di chatbot.

### 6.3 FastAPI Prediction Endpoint

Selain integrasi secara lokal, repository menyediakan FastAPI sebagai alternatif REST API agar model dapat diakses dan dicoba melalui endpoint `/predict`.

Endpoint ini menerima pesan pengguna dalam format JSON dan mengembalikan hasil klasifikasi intent beserta informasi decision score dan status penerimaan prediksi.

#### Request

**Endpoint:** `/predict`

**Method:** `POST`

**Content-Type:** `application/json`

Contoh request:

```http
POST /predict
Content-Type: application/json
```

```json
{
  "text": "Halo kak, saya ingin melakukan booking"
}
```

#### Response

Contoh response:

```json
{
  "intent": "booking",
  "decision_scores": {
    "booking": 0.6322372149394777,
    "darurat": -1.1273520796063845,
    "di_luar_konteks": -1.5636147774814955,
    "minta_admin": -0.6004382097253982,
    "sapaan": -0.2624631176689422,
    "tanya_harga": -1.3069293867253293,
    "tanya_jam_lokasi": -1.167841130839862,
    "tanya_layanan": -1.3872383392741048
  },
  "top_intent": "booking",
  "top_score": 0.6322372149394777,
  "second_intent": "sapaan",
  "second_score": -0.2624631176689422,
  "score_margin": 0.89470033260842,
  "accepted": true,
  "needs_fallback": false,
  "acceptance_reason": "threshold_passed",
  "processed_text": "halo kak, saya ingin melakukan booking"
}
```

#### Response Parameters

| Parameter | Keterangan |
|---|---|
| `intent` | Intent yang diprediksi oleh model. |
| `decision_scores` | Decision score untuk setiap kelas intent. |
| `top_intent` | Intent dengan decision score tertinggi. |
| `top_score` | Decision score tertinggi. |
| `second_intent` | Intent dengan decision score tertinggi kedua. |
| `second_score` | Decision score tertinggi kedua. |
| `score_margin` | Selisih antara `top_score` dan `second_score`. |
| `accepted` | Menunjukkan apakah hasil prediksi memenuhi threshold. |
| `needs_fallback` | Menunjukkan apakah hasil prediksi perlu diteruskan ke mekanisme fallback. |
| `acceptance_reason` | Alasan hasil prediksi diterima atau ditolak. |
| `processed_text` | Pesan pengguna setelah preprocessing.

### 6.4 Testing and Deployment Environment

Pengujian model dan integrasi dilakukan pada lingkungan lokal sebelum proses deployment ke server.

**Hasil Pengujian:**

| Komponen | Status |
|---|---|
| Penyimpanan model menggunakan Joblib | Berhasil |
| Pemuatan model melalui `SklearnIntentClassifier` | Berhasil |
| Integrasi model dengan chatbot | Berhasil |
| Menjalankan FastAPI menggunakan Uvicorn | Berhasil |
| Pengujian endpoint `/predict` melalui Swagger UI | Berhasil |

**Menjalankan FastAPI**

FastAPI dapat dijalankan dari direktori utama proyek menggunakan perintah:

```bash
uvicorn src.api:app --reload
```

Setelah layanan berjalan, Swagger UI dapat diakses melalui alamat:

```text
http://127.0.0.1:8000/docs
```

Melalui Swagger UI, pengguna dapat mencoba endpoint `POST /predict` untuk mengirim pesan dan melihat hasil klasifikasi intent.

**Deployment Environment**

Saat ini, model telah diintegrasikan dengan chatbot Clover Vet dan chatbot masih dijalankan pada lingkungan lokal.

Untuk tahap selanjutnya, chatbot direncanakan akan di-deploy ke server pribadi milik anggota tim agar dapat dijalankan pada lingkungan server.

---

## 7. Project Structure

Berikut merupakan struktur direktori repository Intent Classification:

```text
intent-classification/
├── data/
│   ├── validation_data.csv
│   └── validation_score_analysis.csv
├── models/
│   └── best_model.joblib
├── src/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── inference.py
│   ├── api.py
│   └── evaluate.py
├── tests/
│   └── test_api.py
├── requirements.txt
└── README.md
```

### Directory and File Description

| Direktori/File | Deskripsi |
|---|---|
| `data/` | Menyimpan file dataset untuk validasi dan analisis decision score. |
| `validation_data.csv` | Dataset yang digunakan untuk validasi model. |
| `validation_score_analysis.csv` | File analisis decision score hasil prediksi model. |
| `models/` | Menyimpan model hasil pelatihan. |
| `best_model.joblib` | Model terbaik yang telah disimpan menggunakan Joblib. |
| `src/` | Menyimpan source code utama proyek. |
| `__init__.py` | Menandai direktori `src` sebagai Python package. |
| `preprocessing.py` | Menangani preprocessing teks. |
| `inference.py` | Menangani proses prediksi intent menggunakan model. |
| `api.py` | Menyediakan REST API menggunakan FastAPI. |
| `evaluate.py` | Menangani proses evaluasi model. |
| `tests/` | Menyimpan file pengujian aplikasi. |
| `test_api.py` | Pengujian endpoint API. |
| `requirements.txt` | Daftar dependensi Python yang diperlukan. |
| `README.md` | Dokumentasi proyek dan panduan penggunaan.

---

## 8. Installation and Usage

### 8.1 Requirements

Project ini dikembangkan menggunakan:

- Python 3.11.9
- FastAPI
- Uvicorn
- Scikit-learn
- Joblib
- Pandas
- Pytest
- HTTPX

Daftar dependencies lengkap tersedia pada file `requirements.txt`.

### 8.2 Installation

Clone repository dan masuk ke direktori project:

```bash
git clone https://github.com/Clover-Vet-Capstone/clover-vet-genai-engineer.git
cd intent-classification
```

Install seluruh dependencies:

```bash
pip install -r requirements.txt
```

Pastikan file model `best_model.joblib` tersedia di dalam direktori `models/`.

### 8.3 Running the Model with Python

Model dapat digunakan secara langsung melalui Python tanpa menjalankan FastAPI. Model akan dimuat secara otomatis menggunakan Joblib melalui modul `src/inference.py`.

Contoh penggunaan:

```python
from src.inference import predict_intent

result = predict_intent(
    "Halo kak, saya ingin melakukan booking"
)

print(result)
```

Fungsi `predict_intent()` menghasilkan informasi berupa:

- `intent`: hasil klasifikasi intent.
- `decision_scores`: nilai decision score untuk setiap kelas.
- `top_intent`: intent dengan decision score tertinggi.
- `top_score`: decision score tertinggi.
- `second_intent`: intent dengan decision score tertinggi kedua.
- `second_score`: decision score tertinggi kedua.
- `score_margin`: selisih antara dua decision score tertinggi.
- `accepted`: status penerimaan hasil prediksi berdasarkan threshold.
- `needs_fallback`: penanda apakah prediksi memerlukan fallback.
- `acceptance_reason`: alasan penerimaan atau penolakan hasil prediksi.
- `processed_text`: teks setelah preprocessing.

### 8.4 Running the FastAPI

Selain digunakan secara langsung melalui Python, model juga dapat diakses melalui REST API menggunakan FastAPI.

Jalankan perintah berikut dari direktori utama project:

```bash
uvicorn src.api:app --reload
```

Setelah server berjalan, API dapat diakses melalui:

- **API Documentation (Swagger UI):** `http://127.0.0.1:8000/docs`
- **Prediction Endpoint:** `POST http://127.0.0.1:8000/predict`

Endpoint `/predict` menerima request dalam format JSON:

```json
{
  "text": "Halo kak, saya ingin melakukan booking"
}
```

### 8.5 Example Prediction

**Input:**

```json
{
  "text": "Halo kak, saya ingin melakukan booking"
}
```

**Output:**

```json
{
  "intent": "booking",
  "top_intent": "booking",
  "top_score": 0.6322372149394777,
  "second_intent": "sapaan",
  "second_score": -0.2624631176689422,
  "score_margin": 0.89470033260842,
  "accepted": true,
  "needs_fallback": false,
  "acceptance_reason": "threshold_passed",
  "processed_text": "halo kak, saya ingin melakukan booking"
}
```

Selain informasi tersebut, response API juga menyertakan `decision_scores` yang berisi nilai decision score dari seluruh kelas intent.

**Note:** Model menggunakan Linear SVC sehingga hasil prediksi disertai decision score, bukan probabilitas confidence. Keputusan penerimaan prediksi ditentukan menggunakan threshold `TOP_THRESHOLD` dan `MARGIN_THRESHOLD`.

---

## 9. Conclusion

Project Intent Classification dikembangkan untuk mengenali maksud pesan pengguna pada chatbot Clover Vet sehingga chatbot dapat menentukan alur penanganan yang sesuai berdasarkan intent yang terdeteksi.

Berdasarkan proses pengembangan dan evaluasi, model **TF-IDF + Linear SVC** dipilih sebagai model terbaik setelah melalui proses hyperparameter tuning menggunakan GridSearchCV. Model akhir memperoleh hasil evaluasi pada data testing sebagai berikut:

| Metric | Score |
|---|---:|
| Accuracy | 0.82 |
| Macro Precision | 0.83 |
| Macro Recall | 0.83 |
| Macro F1 | 0.82 |

Model telah berhasil diintegrasikan dengan chatbot menggunakan mekanisme pemuatan model secara lokal melalui Joblib. Selain itu, model juga menyediakan FastAPI sebagai alternatif akses prediksi melalui REST API.

Meskipun memperoleh performa yang cukup baik, model masih memiliki keterbatasan dalam mengklasifikasikan beberapa intent, terutama `di_luar_konteks` dan `tanya_layanan`. Hal ini menunjukkan bahwa masih terdapat pesan yang memiliki kemiripan konteks sehingga berpotensi menghasilkan prediksi yang kurang tepat.

Untuk pengembangan selanjutnya, beberapa hal yang dapat dilakukan antara lain:

- Menambah variasi data percakapan nyata dari pengguna Clover Vet.
- Meningkatkan kualitas dan keberagaman dataset untuk setiap kelas intent.
- Melakukan evaluasi dan optimasi model secara berkala untuk meningkatkan performa klasifikasi.
- Mengembangkan threshold dan mekanisme fallback agar penanganan prediksi yang kurang meyakinkan menjadi lebih baik.

Dengan pengembangan tersebut, model diharapkan dapat mengenali intent pengguna secara lebih akurat dan mendukung proses komunikasi antara pelanggan dan Clover Vet melalui chatbot.