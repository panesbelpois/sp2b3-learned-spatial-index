# 🌊 Implementasi Learned Indexes untuk Optimisasi Query Spasial pada Sistem Peringatan Dini Banjir Bandang

![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-PostGIS-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Kafka](https://img.shields.io/badge/Apache_Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit_Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

Selamat datang di repositori proyek **Kelompok 4**! 🚀 Proyek ini membangun sistem cerdas untuk **Early Warning System (EWS) Banjir Bandang** dengan memanfaatkan inovasi terbaru dalam optimasi database spasial menggunakan *Machine Learning*.

---

## 👥 Tim Kelompok 4

Proyek ini dikembangkan oleh:

| Nama | NIM |
| :--- | :--- |
| **Fanisa Aulia Safitri** | 123140121 |
| **Refi Ikhsanti** | 123140126 |
| **Choirunnisa Syawaldina** | 123140136 |
| **Anisah Octa Rohila** | 123140137 |
| **Keira Lakeisha Fachra Fuady** | 123140142 |
| **Mega Zayyani** | 123140180 |

---

## 📖 Konteks Teknis Proyek

Kami membangun sebuah arsitektur data modern yang mengintegrasikan **aliran data real-time (Apache Kafka)** dengan **database spasial (PostgreSQL dengan PostGIS)** untuk memproses data hidrometeorologi. 

Fokus utama dari riset proyek ini adalah **optimasi performa kueri** database. Kami mengimplementasikan **SLBRIN (Spatial Learned Block Range Index)**—sebuah pendekatan modern yang menggantikan indeks B-Tree/GiST konvensional dengan model *Machine Learning*. Model yang digunakan adalah **Decision Tree Regressor** dari *Scikit-Learn*. 

Target utama kami adalah menekan latensi pencarian data spasial hingga **di bawah 200ms** pada dataset historis kami yang berisi 6.237 baris data (meliputi *Rainfall, Elevation, Slope*, dll).

---

## ✨ Fitur Utama

- 🌪️ **Streaming Data Real-time:** Simulasi pengiriman data sensor IoT secara instan menggunakan Apache Kafka.
- 🧠 **Smart Spatial Indexing:** Menggunakan model ML (Decision Tree) untuk memprediksi posisi data (SLBRIN), mempercepat pencarian data spasial.
- 🚨 **Sistem Deteksi Otomatis:** Memantau parameter hidrometeorologi secara *live* dan memberikan status peringatan dini (**AMAN** atau **AWAS**).
- 📊 **Benchmark Terintegrasi:** Dilengkapi dengan *script* otomatis untuk mengukur dan membandingkan latensi kueri antara indeks bawaan database dengan indeks yang dipelajari (Learned Index).

---

## 🏗️ Arsitektur Sistem

Arsitektur sistem dibangun agar *scalable* dan mampu memproses data dengan cepat:
1. **Data Ingestion:** Sensor IoT (disimulasikan oleh `producer.py`) mengirim data kondisi cuaca/alam ke topik Kafka.
2. **Stream Processing & Storage:** `consumer.py` membaca data dari Kafka dan menyimpannya ke dalam PostgreSQL/PostGIS.
3. **Learned Indexing:** Dataset yang ada (dari `import_csv.py`) dilatih menggunakan algoritma Decision Tree (`train_slbrin.py`) untuk membentuk SLBRIN.
4. **EWS & Analytics:** `ews_detector.py` memproses *query* dengan cepat berkat SLBRIN, mengevaluasi status banjir, sementara `benchmark.py` melakukan pengujian performa sistem.

---

## 📁 Struktur Folder

Berikut adalah daftar file utama di dalam proyek ini beserta fungsinya:

- 🐳 **`docker-compose.yml`** : File konfigurasi untuk menjalankan layanan infrastruktur (PostgreSQL & Apache Kafka) dalam *container*.
- 📤 **`producer.py`** : Script untuk menyimulasikan data *streaming* dari sensor IoT ke Kafka.
- 📥 **`consumer.py`** : Script untuk mengonsumsi data *streaming* dari Kafka dan menyimpannya ke database.
- 🗄️ **`import_csv.py`** : Script untuk memigrasikan dataset historis asli ke dalam PostgreSQL.
- 🤖 **`train_slbrin.py`** : Script *Machine Learning* untuk melatih model SLBRIN menggunakan Scikit-Learn.
- ⏱️ **`benchmark.py`** : Script untuk menjalankan tes performa (*query speed*) dan menghasilkan grafik visual (`benchmark_result.png`).
- ⚠️ **`ews_detector.py`** : Sistem utama untuk menyimulasikan deteksi status bencana berdasarkan threshold data masuk.

---

## 🚀 Cara Instalasi & Menjalankan

Ikuti langkah-langkah berikut untuk menjalankan sistem ini di komputer Anda:

### 1. Persiapan Infrastruktur (Docker)
Pastikan Docker sudah terinstal, lalu jalankan perintah ini di terminal:
```bash
docker-compose up -d
```
*Ini akan menjalankan PostgreSQL (dengan PostGIS) dan Apache Kafka.*

### 2. Impor Data Historis
Siapkan tabel dan masukkan data awal:
```bash
python import_csv.py
```

### 3. Latih Model Learned Index (SLBRIN)
Latih model ML untuk membuat indeks spasial:
```bash
python train_slbrin.py
```

### 4. Jalankan Simulasi Streaming (IoT & EWS)
Buka beberapa terminal berbeda untuk menjalankan aliran data:
- **Terminal 1 (Jalankan Sensor):**
  ```bash
  python producer.py
  ```
- **Terminal 2 (Simpan Data Real-time):**
  ```bash
  python consumer.py
  ```
- **Terminal 3 (Jalankan Deteksi Banjir):**
  ```bash
  python ews_detector.py
  ```

### 5. Evaluasi Performa
Untuk melihat perbandingan kecepatan:
```bash
python benchmark.py
```
*(Hasil grafik akan tersimpan sebagai `benchmark_result.png`)*

---

## 📈 Analisis Performa

Berdasarkan pengujian ekstensif yang dilakukan pada **6.237 baris data hidrometeorologi**, pendekatan Learned Index (**SLBRIN**) terbukti memberikan keunggulan performa yang luar biasa! 🏆

Sistem berhasil menunjukkan **peningkatan kecepatan pencarian (*speedup*) secara signifikan** dibandingkan indeks spasial konvensional (seperti GiST/B-Tree bawaan PostgreSQL). Dengan memanfaatkan prediksi dari Decision Tree Regressor, pencarian blok data menjadi jauh lebih efisien, memangkas *I/O operations*.

Target performa tercapai dengan gemilang: **Latensi kueri berhasil ditekan hingga konsisten berada di bawah batas 200ms**, memastikan bahwa Sistem Peringatan Dini (EWS) dapat memberikan notifikasi bencana dengan instan dan tanpa *delay* yang berarti. ⚡

---
*Dibuat dengan ❤️ oleh Kelompok 4*
