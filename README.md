# Dashboard Dampak Diskon terhadap Penjualan dan Profitabilitas E-Commerce

Dashboard interaktif yang dibuat dengan Python (Streamlit, Plotly, pandas): 6 KPI, 6 grafik, dan 3 filter.

Sumber data: [E-Commerce Sales and Customer Analytics, Kaggle](https://www.kaggle.com/datasets/datascikhan/e-commerce-sales-and-customer-analytics)

## Isi folder

| Berkas | Fungsi |
|---|---|
| `app.py` | Kode dashboard |
| `data_dashboard.csv` | Data bersih versi ringkas (15 kolom, tanpa data pribadi) |
| `requirements.txt` | Daftar pustaka Python |
| `.streamlit/config.toml` | Warna dan tema |

## Menjalankan di laptop

Buka terminal di folder ini, lalu jalankan:

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Dashboard terbuka di http://localhost:8501. Tekan Ctrl+C di terminal untuk berhenti.

## Membuat tautan yang dapat diakses

1. Buat repositori GitHub publik, lalu unggah semua isi folder ini.
2. Masuk ke https://share.streamlit.io dengan akun GitHub.
3. Pilih **Create app**, lalu pilih repositori itu, cabang `main`, dan berkas `app.py`.
4. Klik **Deploy**. Tautan `https://….streamlit.app` yang muncul adalah tautan dashboard.
