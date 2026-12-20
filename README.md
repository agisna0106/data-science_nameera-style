# Nameera Style --- Research Dashboard

Aplikasi demonstrasi penelitian untuk menganalisis data permintaan
produk pakaian dan mengklasifikasikan prioritas persediaan berdasarkan
kombinasi jenis produk, kelompok usia, ukuran, dan warna.

**Judul penelitian:**

> Analisis Data Permintaan untuk Klasifikasi Prioritas Persediaan Warna
> Pakaian Menggunakan Random Forest Classifier pada Nameera Style

Aplikasi dibangun menggunakan **Python, Streamlit, SQLite, SQLAlchemy,
dan scikit-learn**. Fokus aplikasi adalah mendemonstrasikan alur
analisis data dan eksperimen machine learning, bukan menjadi sistem
operasional pengelolaan persediaan.

------------------------------------------------------------------------

## Fitur Aplikasi

-   Import dataset penjualan dari file Excel.
-   Pembersihan dan transformasi data.
-   Penyimpanan data menggunakan SQLite.
-   Database Explorer untuk memeriksa data yang telah diimpor.
-   Exploratory Data Analysis (EDA).
-   Feature engineering dan pembentukan label prioritas.
-   Eksperimen klasifikasi menggunakan beberapa model machine learning.
-   Evaluasi model menggunakan stratified group cross-validation.
-   Interpretasi model melalui confusion matrix dan feature importance.
-   Dashboard ringkasan hasil penelitian.

## Teknologi

  Teknologi       Kegunaan
  --------------- ---------------------------------------------
  Python          Bahasa pemrograman utama
  Streamlit       Antarmuka aplikasi
  SQLite          Database lokal
  SQLAlchemy      ORM dan pengelolaan database
  Pandas, NumPy   Pengolahan data
  Scikit-learn    Preprocessing, training, dan evaluasi model
  Plotly          Visualisasi interaktif
  OpenPyXL        Membaca file Excel

------------------------------------------------------------------------

## Struktur Proyek

``` text
nameera-style-research/
├── app.py
├── requirements.txt
├── pages/
│   ├── 01_Dashboard.py
│   ├── 03_Database_Explorer.py
│   ├── 04_Exploratory_Data_Analysis.py
│   ├── 05_Model_Evaluation.py
│   └── 06_Model_Interpretation.py
├── src/
│   ├── database/
│   │   ├── connection.py
│   │   ├── models.py
│   │   ├── init_db.py
│   │   ├── repository.py
│   │   ├── feature_repository.py
│   │   └── metrics_repository.py
│   ├── data/
│   │   ├── importer.py
│   │   ├── cleaner.py
│   │   └── transformer.py
│   ├── analysis/
│   │   └── eda.py
│   ├── machine_learning/
│   │   ├── feature_engineering.py
│   │   ├── training.py
│   │   └── interpretation.py
│   └── visualization/
├── data/
│   └── nameera.db
├── artifacts/
│   ├── models/
│   └── results/
└── tests/
```

> Struktur di atas menggambarkan susunan modul utama. File hasil
> eksperimen dan database lokal dapat dibuat ketika aplikasi dijalankan.

------------------------------------------------------------------------

## Persyaratan

-   Python 3.11 direkomendasikan.
-   pip.
-   Git (opsional, untuk pengelolaan repository).

## Instalasi

### 1. Clone repository

``` bash
git clone <URL_REPOSITORY>
cd nameera-style-research
```

Ganti `<URL_REPOSITORY>` dengan URL repository GitHub Anda.

### 2. Buat virtual environment

Windows PowerShell:

``` powershell
py -3.11 -m venv venv
```

Aktifkan environment:

``` powershell
.\venv\Scripts\Activate.ps1
```

Jika PowerShell memblokir aktivasi script, Anda dapat menggunakan
Command Prompt:

``` bat
venv\Scripts\activate.bat
```

### 3. Install dependencies

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Inisialisasi database

Jalankan perintah inisialisasi database sesuai modul proyek:

``` powershell
python -m src.database.init_db
```

Jika proyek Anda menggunakan mekanisme inisialisasi lain, ikuti
implementasi `src/database/init_db.py`.

### 5. Jalankan aplikasi

``` powershell
streamlit run app.py
```

Streamlit akan menampilkan alamat lokal aplikasi pada terminal,
biasanya:

``` text
http://localhost:8501
```

------------------------------------------------------------------------

## Alur Penggunaan

1.  Jalankan aplikasi Streamlit.
2.  Buka halaman import dataset dan unggah file Excel dengan format yang
    didukung importer.
3.  Periksa hasil import dan preprocessing melalui Database Explorer.
4.  Tinjau distribusi dan pola permintaan melalui halaman Exploratory
    Data Analysis.
5.  Jalankan proses feature engineering dan labeling.
6.  Jalankan eksperimen training dan evaluasi model.
7.  Jalankan proses interpretasi model.
8.  Buka Dashboard untuk melihat ringkasan dataset dan hasil eksperimen.

### Skrip eksperimen

Jika skrip berikut tersedia pada root proyek, jalankan dari direktori
utama repository:

``` powershell
python save_features.py
python run_experiments.py
python save_metrics.py
python run_interpretation.py
```

Urutan tersebut menjalankan penyimpanan fitur dan label, eksperimen
model, penyimpanan ringkasan metrik, serta pembuatan hasil interpretasi.

------------------------------------------------------------------------

## Dataset dan Variabel Penelitian

Unit analisis klasifikasi adalah **SKU**, yaitu kombinasi dari:

-   Jenis produk.
-   Kelompok usia.
-   Ukuran.
-   Warna.

Dataset penelitian yang digunakan dalam pengembangan aplikasi memiliki
ringkasan berikut:

  Informasi                Jumlah
  ---------------------- --------
  Transaksi                   434
  Baris item penjualan      1.100
  SKU unik                     63
  Warna produk                  4

Warna produk yang dianalisis adalah Rose Pink, Iron Grey, Black, dan
Sage Green.

### Fitur model

Fitur numerik permintaan awal:

-   `early_count`
-   `early_share`
-   `early_rank_pct`
-   `early_in_color`
-   `color_share_early`

Atribut produk kategorikal:

-   `product_type`
-   `age_group`
-   `size`
-   `color`

`final_count` digunakan untuk membentuk label berdasarkan permintaan
akhir dan **tidak digunakan sebagai fitur prediktor**, untuk menghindari
data leakage.

### Metode labeling

Eksperimen menggunakan dua skenario pelabelan:

1.  **Median Threshold (8 pcs):** SKU dengan permintaan akhir minimal 8
    pcs masuk kelas prioritas tinggi.
2.  **Top 19 SKU:** 19 SKU dengan permintaan akhir tertinggi masuk kelas
    prioritas tinggi.

### Model yang dievaluasi

-   Majority Baseline.
-   Naive Early-Rank Baseline.
-   Logistic Regression.
-   Decision Tree.
-   Random Forest.
-   Random Forest dengan atribut produk saja.

Evaluasi menggunakan `StratifiedGroupKFold` dengan 5 fold dan 20
pengulangan. Pengelompokan berdasarkan SKU digunakan agar baris dari SKU
yang sama tidak tersebar antara data latih dan data uji dalam satu
pengulangan.

Metrik evaluasi meliputi accuracy, precision, recall, dan F1-score.

------------------------------------------------------------------------

## Catatan Metodologi dan Batasan

-   Dataset penelitian merepresentasikan satu periode Purchase Order.
-   Dataset tidak menyediakan tanggal transaksi yang memadai; urutan
    transaksi digunakan sebagai pendekatan urutan waktu.
-   Hasil eksperimen bersifat analitis dan demonstratif, bukan jaminan
    performa pada periode pembelian lain.
-   Confusion matrix interpretasi yang menggabungkan 20 pengulangan
    merupakan akumulasi prediksi out-of-fold berulang, bukan jumlah SKU
    unik.
-   Feature importance Random Forest berbasis impurity bersifat
    deskriptif dan perlu ditafsirkan dengan mempertimbangkan kemungkinan
    bias serta korelasi antarfitur.
-   Hasil model tidak boleh dianggap sebagai sistem rekomendasi
    persediaan yang siap digunakan secara operasional tanpa validasi
    pada data tambahan.

------------------------------------------------------------------------

## File dan Artefak Lokal

Aplikasi dapat menghasilkan file lokal seperti:

``` text
data/nameera.db
artifacts/results/
artifacts/models/
```

File database, model, dan hasil eksperimen dapat berisi data atau
artefak lokal. Periksa isi dan kebijakan repository sebelum
mengunggahnya ke GitHub.

Jangan unggah data pelanggan, nomor telepon, alamat, kredensial, token,
atau informasi rahasia ke repository publik.

Contoh `.gitignore`:

``` gitignore
venv/
__pycache__/
*.py[cod]
.env
.streamlit/secrets.toml

# Local database and generated artifacts
data/*.db
artifacts/models/*
artifacts/results/*
```

Jika repository memang perlu menyertakan artefak tertentu untuk
demonstrasi, pilih file yang aman dan dokumentasikan cara
mendapatkannya.

------------------------------------------------------------------------

## Pengembangan

Untuk menjalankan aplikasi dalam mode pengembangan:

``` powershell
streamlit run app.py
```

Pastikan perintah dijalankan dari direktori root proyek agar import
modul `src` dan path file relatif dapat ditemukan.

## Lisensi

Tambahkan informasi lisensi sesuai keputusan pemilik repository. Jika
belum menentukan lisensi, jangan mengasumsikan bahwa kode dapat
digunakan ulang secara bebas.

------------------------------------------------------------------------

**Project purpose:** Academic research demonstration for data analysis
and machine learning classification of clothing inventory demand
priorities at Nameera Style.
