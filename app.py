"""Dashboard interaktif: dampak diskon terhadap penjualan dan laba e-commerce.

Menjalankan:  python -m streamlit run app.py
Data dashboard (data_dashboard.csv) dibuat oleh Analisis_Ecommerce.ipynb.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BERKAS = Path(__file__).parent / "data_dashboard.csv"
SUMBER = "https://www.kaggle.com/datasets/datascikhan/e-commerce-sales-and-customer-analytics"
BIRU, ORANYE, ABU = "#2a78d6", "#eb6834", "#666666"
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
SEGMEN = ["Consumer", "Business", "Premium", "VIP"]

st.set_page_config(page_title="Dashboard Diskon dan Laba E-Commerce", page_icon="📊", layout="wide")
st.markdown(
    "<style>.block-container{padding-top:2rem;padding-bottom:1.5rem;padding-left:2.5rem;padding-right:2.5rem;max-width:1600px}"
    "h1{font-size:1.9rem!important;padding-bottom:.2rem!important}"
    "[data-testid=stMetricValue],[data-testid=stMetricValue] *{font-size:1.3rem!important;font-weight:700}"
    "[data-testid=stMetricLabel] *{font-size:.82rem!important}</style>",
    unsafe_allow_html=True,
)


# ---------- Fungsi bantu ----------
@st.cache_data
def muat_data():
    return pd.read_csv(BERKAS, parse_dates=["order_date"])


def angka(x, desimal=0):
    """Format angka Indonesia: 1234.5 -> 1.234,5"""
    teks = f"{x:,.{desimal}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return teks.replace("-", "−")


def uang(x):
    """Nilai USD dengan satuan yang sesuai besarnya."""
    if abs(x) >= 1e6:
        return f"{angka(x / 1e6, 2 if abs(x) < 1e7 else 1)} juta USD"
    if abs(x) >= 1e4:
        return f"{angka(x / 1e3, 1)} ribu USD"
    return f"{angka(x)} USD"


def skala(maks):
    """Pembagi dan nama satuan untuk sumbu grafik."""
    return (1e6, "juta USD") if maks >= 1e6 else (1e3, "ribu USD")


def rapikan(fig, judul, x, y, legenda=False):
    """Gaya yang sama untuk semua grafik."""
    fig.update_layout(
        title=dict(text=f"<b>{judul}</b>", font=dict(size=16, color="#191919"), x=0, xref="container", y=0.98, yanchor="top"),
        height=350, margin=dict(l=8, r=12, t=76 if legenda else 48, b=8), separators=",.",
        font=dict(family="Segoe UI, Arial, sans-serif", size=12, color=ABU),
        paper_bgcolor="white", plot_bgcolor="white", showlegend=legenda,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0), hoverlabel=dict(font_size=13),
    )
    fig.update_xaxes(title=x, gridcolor="#e6e9ee", zeroline=False, linecolor="#c3cad5", automargin=True)
    fig.update_yaxes(title=y, gridcolor="#e6e9ee", zeroline=False, automargin=True, title_standoff=12, ticksuffix=" ")
    return fig


# ---------- Grafik ----------
def grafik_tren(d):
    s = d.groupby("periode").net_sales.sum()
    # Bulan dari tahun yang tidak dipilih dibuat kosong supaya garis terputus, bukan tersambung
    s = s.reindex(pd.period_range(s.index[0], s.index[-1], freq="M").astype(str))
    bagi, satuan = skala(s.max())
    nama = [f"{BULAN[int(p[5:]) - 1]} {p[:4]}" for p in s.index]
    fig = go.Figure(go.Scatter(
        x=pd.to_datetime(s.index + "-01"), y=s / bagi, customdata=nama, mode="lines+markers",
        line=dict(color=BIRU, width=2), marker=dict(size=4),
        hovertemplate="%{customdata}<br>%{y:,.2f} " + satuan + "<extra></extra>"))
    rapikan(fig, "1. Tren penjualan bersih bulanan", "Bulan pesanan", f"Penjualan ({satuan})")
    # Label sumbu: tiap Januari, atau tiap bulan bila hanya satu tahun
    langkah = [p for p in s.index if len(s) <= 12 or p.endswith("-01")]
    label = [BULAN[int(p[5:]) - 1] + (f"<br>{p[:4]}" if i == 0 or p.endswith("-01") else "") for i, p in enumerate(langkah)]
    fig.update_xaxes(tickvals=[f"{p}-01" for p in langkah], ticktext=label, tickangle=0, showgrid=False)
    fig.update_yaxes(rangemode="tozero")
    p = s.idxmax()
    akhir = d.loc[d.bulan >= 11, "net_sales"].sum() / s.sum() * 100
    return fig, (f"Puncaknya **{BULAN[int(p[5:]) - 1]} {p[:4]}** ({uang(s.max())}). "
                 f"November–Desember menyumbang **{angka(akhir, 1)}%** penjualan.")


def grafik_negara(d):
    s = d.groupby("customer_country").net_sales.sum().sort_values()
    bagi, satuan = skala(s.max())
    fig = go.Figure(go.Bar(
        x=s / bagi, y=s.index, orientation="h", marker_color=BIRU, width=0.62,
        text=[angka(v / bagi, 1) for v in s], textposition="outside", cliponaxis=False,
        customdata=s / s.sum() * 100,
        hovertemplate="%{y}<br>%{x:,.2f} " + satuan + " (%{customdata:.1f}%)<extra></extra>"))
    rapikan(fig, "2. Penjualan bersih menurut negara", f"Penjualan ({satuan})", "Negara")
    fig.update_xaxes(range=[0, s.max() / bagi * 1.14])
    kosong = (7 - len(s)) / 2  # tebal batang tetap sama walau negara yang dipilih sedikit
    fig.update_yaxes(showgrid=False, range=[-0.5 - kosong, len(s) - 0.5 + kosong])
    if len(s) == 1:
        return fig, f"Hanya **{s.index[0]}** yang tampil, dengan penjualan {uang(s.iloc[0])}."
    return fig, f"**{s.index[-1]}** terbesar: {uang(s.iloc[-1])} atau **{angka(s.iloc[-1] / s.sum() * 100, 1)}%** dari penjualan negara terpilih."


def grafik_histogram(d):
    tepi = np.arange(0, 5001, 250)
    n, _ = np.histogram(d.net_sales.clip(upper=5249), bins=np.append(tepi, 5250))
    ket = [f"{angka(a)} sampai <{angka(a + 250)} USD" for a in tepi[:-1]] + ["5.000 USD ke atas"]
    fig = go.Figure(go.Bar(
        x=tepi + 125, y=n, width=242, marker_color=BIRU, customdata=ket,
        hovertemplate="%{customdata}<br>%{y:,.0f} pesanan<extra></extra>"))
    rapikan(fig, "3. Distribusi nilai pesanan", "Nilai pesanan (USD), lebar kelas 250", "Jumlah pesanan")
    fig.update_xaxes(tickvals=[0, 1000, 2000, 3000, 4000, 5000], ticktext=["0", "1.000", "2.000", "3.000", "4.000", "≥5.000"], showgrid=False)
    fig.update_yaxes(tickformat=",d")
    med, rata = d.net_sales.median(), d.net_sales.mean()
    fig.add_vline(x=med, line=dict(color=ORANYE, width=2, dash="dash"))
    fig.add_annotation(x=med, y=1, yref="paper", text=f"Median {angka(med)} USD", showarrow=False, xanchor="left", xshift=6, font=dict(color="#191919"))
    bentuk = "menceng ke kanan" if d.net_sales.skew() > 0.5 else "tidak menceng kuat"
    return fig, f"Median **{angka(med)} USD**, rata-rata **{angka(rata)} USD**. Distribusinya {bentuk}."


def grafik_scatter(d):
    c = d.sample(min(1500, len(d)), random_state=42)
    fig = go.Figure(go.Scatter(
        x=c.discount_pct, y=c.profit_margin_percentage, mode="markers", name="Pesanan",
        marker=dict(color=BIRU, size=6, opacity=0.45),
        hovertemplate="Diskon %{x:.1f}%<br>Margin %{y:.1f}%<extra></extra>"))
    r = d.discount_pct.corr(d.profit_margin_percentage)
    m, b = np.polyfit(d.discount_pct, d.profit_margin_percentage, 1)
    xs = np.array([d.discount_pct.min(), d.discount_pct.max()])
    fig.add_scatter(x=xs, y=m * xs + b, mode="lines", line=dict(color=ORANYE, width=3), hoverinfo="skip")
    rapikan(fig, "4. Diskon dan margin laba per pesanan", "Diskon (% penjualan kotor)", "Margin laba (%)")
    arah = "negatif" if r < 0 else "positif"
    kuat = "kuat" if abs(r) >= 0.6 else "sedang" if abs(r) >= 0.4 else "lemah"
    ket = f" Titik yang tampil adalah sampel acak {angka(len(c))} pesanan." if len(c) < len(d) else ""
    return fig, f"Korelasi **r = {angka(r, 2)}** ({arah}, {kuat}) dari {angka(len(d))} pesanan.{ket}"


def grafik_boxplot(d):
    fig, med = go.Figure(), {}
    for s in [s for s in SEGMEN if s in set(d.customer_segment)]:
        v = d.loc[d.customer_segment == s, "profit_margin_percentage"]
        q1, q2, q3 = v.quantile([0.25, 0.5, 0.75])
        bawah, atas = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        dalam, luar = v[v.between(bawah, atas)], v[~v.between(bawah, atas)]
        med[s] = q2
        # Kuartil dihitung di Python supaya browser tidak memuat ratusan ribu titik
        fig.add_box(x=[s], q1=[q1], median=[q2], q3=[q3], lowerfence=[dalam.min()], upperfence=[dalam.max()],
                    name=s, line=dict(color=BIRU, width=2), fillcolor="#cfe2f8", width=0.5, hoverinfo="y")
        fig.add_scatter(x=[s] * len(luar), y=luar, mode="markers", marker=dict(color=ABU, size=4, opacity=0.35),
                        hovertemplate="Pencilan %{y:.1f}%<extra></extra>")
    rapikan(fig, "5. Sebaran margin laba menurut segmen", "Segmen pelanggan", "Margin laba (%)")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(hoverformat=".1f")
    if len(med) < 2:
        return fig, f"Median margin {', '.join(f'{k} **{angka(v, 1)}%**' for k, v in med.items())}."
    a, z = max(med, key=med.get), min(med, key=med.get)
    return fig, f"Median tertinggi **{a}** ({angka(med[a], 1)}%), terendah **{z}** ({angka(med[z], 1)}%). Titik abu-abu adalah pencilan."


def grafik_musiman(d):
    g = d.groupby("bulan")[["net_sales", "profit", "gross_sales", "discount_amount"]].sum()
    margin, diskon = g.profit / g.net_sales * 100, g.discount_amount / g.gross_sales * 100
    x = [BULAN[i - 1] for i in g.index]
    fig = go.Figure()
    for nama, y, warna in (("Margin laba", margin, BIRU), ("Tingkat diskon", diskon, ORANYE)):
        fig.add_scatter(x=x, y=y, name=nama, mode="lines+markers", line=dict(color=warna, width=2), marker=dict(size=8),
                        hovertemplate="%{y:.1f}%")
    rapikan(fig, "6. Margin laba dan tingkat diskon per bulan", "Bulan (gabungan tahun terpilih)", "Persen (%)", legenda=True)
    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(showgrid=False, tickangle=0, tickfont_size=10.5)
    fig.update_yaxes(rangemode="tozero")
    puncak = d.bulan >= 11
    a, b = d[puncak], d[~puncak]
    if a.empty or b.empty:
        return fig, "Pilihan ini tidak memuat kedua musim, jadi perbandingan tidak dihitung."
    bln = lambda t: t.periode.nunique()
    naik = lambda k: (a[k].sum() / bln(a)) / (b[k].sum() / bln(b)) * 100 - 100
    kata = lambda v: f"{'naik' if v >= 0 else 'turun'} **{angka(abs(v), 1)}%**"
    return fig, (f"Pada Nov–Des penjualan per bulan {kata(naik('net_sales'))}, sedangkan laba {kata(naik('profit'))} "
                 f"dibanding Jan–Okt.")


# ---------- Halaman ----------
df = muat_data()
st.title("Dampak Diskon terhadap Penjualan dan Profitabilitas E-Commerce, 2021–2025")
st.caption(f"Sumber data: [E-Commerce Sales and Customer Analytics, Kaggle]({SUMBER}). "
           f"{angka(len(df))} pesanan dari tujuh negara. Nilai uang dalam USD.")

# Filter: kosong berarti semua
k1, k2, k3 = st.columns(3)
tahun = k1.multiselect("Filter 1: Tahun", sorted(df.tahun.unique()), placeholder="Semua tahun", key="tahun")
negara = k2.multiselect("Filter 2: Negara", sorted(df.customer_country.unique()), placeholder="Semua negara", key="negara")
kanal = k3.multiselect("Filter 3: Kanal penjualan", sorted(df.sales_channel.unique()), placeholder="Semua kanal", key="kanal")

semua = df
if tahun:
    semua = semua[semua.tahun.isin(tahun)]
if negara:
    semua = semua[semua.customer_country.isin(negara)]
if kanal:
    semua = semua[semua.sales_channel.isin(kanal)]
selesai = semua[semua.order_status == "Completed"]  # penjualan dan laba hanya dari pesanan selesai

if len(selesai) < 2:
    st.warning("Tidak ada cukup pesanan untuk pilihan ini. Ubah filternya.")
    st.stop()

jual, laba = selesai.net_sales.sum(), selesai.profit.sum()
gagal = semua.order_status.isin(["Returned", "Cancelled"]).mean() * 100
KPI = [
    ("Penjualan bersih", uang(jual), "Jumlah net_sales pesanan Completed"),
    ("Pesanan selesai", angka(len(selesai)), "Banyaknya pesanan berstatus Completed"),
    ("Rata-rata nilai pesanan", f"{angka(selesai.net_sales.mean())} USD", "Penjualan bersih ÷ pesanan selesai"),
    ("Tingkat diskon", f"{angka(selesai.discount_amount.sum() / selesai.gross_sales.sum() * 100, 1)}%", "Jumlah diskon ÷ penjualan kotor, pesanan Completed"),
    ("Margin laba", f"{angka(laba / jual * 100, 1)}%", "Jumlah laba ÷ penjualan bersih, pesanan Completed"),
    ("Retur + batal", f"{angka(gagal, 1)}%", "(Returned + Cancelled) ÷ semua pesanan"),
]
for kolom, (nama, nilai, arti) in zip(st.columns(6), KPI):
    kolom.metric(nama, nilai, help=arti, border=True)

tab1, tab2, tab3 = st.tabs(["Dashboard", "Statistik deskriptif", "Tentang data"])

with tab1:
    grafik = [
        (grafik_tren, "Bagaimana tren penjualan bulanan, dan kapan puncaknya?"),
        (grafik_negara, "Negara mana yang menyumbang penjualan terbesar?"),
        (grafik_histogram, "Bagaimana distribusi nilai pesanan?"),
        (grafik_scatter, "Bagaimana hubungan diskon dengan margin laba?"),
        (grafik_boxplot, "Bagaimana sebaran margin laba antarsegmen?"),
        (grafik_musiman, "Apakah laba ikut naik saat penjualan memuncak?"),
    ]
    for baris in (grafik[:3], grafik[3:]):
        for kolom, (buat, pertanyaan) in zip(st.columns(3), baris):
            with kolom.container(border=True):
                fig, jawaban = buat(selesai)
                st.plotly_chart(fig, width="stretch", theme=None, key=buat.__name__, config={"displayModeBar": False})
                st.caption(pertanyaan)
                st.markdown(jawaban)

with tab2:
    st.markdown(f"Dihitung dari **{angka(len(selesai))}** pesanan Completed sesuai filter.")
    nama = {"net_sales": "Nilai pesanan (USD)", "profit": "Laba per pesanan (USD)", "discount_pct": "Diskon (%)",
            "profit_margin_percentage": "Margin laba (%)", "quantity": "Jumlah barang (unit)"}
    t = selesai[list(nama)].agg(["mean", "median", "std", "min", "max"]).T
    t.insert(3, "q1", selesai[list(nama)].quantile(0.25))
    t.insert(4, "q3", selesai[list(nama)].quantile(0.75))
    t.index = t.index.map(nama)
    t.columns = ["Mean", "Median", "Standar deviasi", "Kuartil 1", "Kuartil 3", "Minimum", "Maksimum"]
    t = t[["Mean", "Median", "Standar deviasi", "Minimum", "Kuartil 1", "Kuartil 3", "Maksimum"]]
    st.table(t.map(lambda v: angka(v, 2)))
    f = semua.order_status.value_counts()
    st.markdown("**Status pesanan (semua pesanan sesuai filter)**")
    st.table(pd.DataFrame({"Frekuensi": f.map(angka), "Persentase": (f / len(semua) * 100).map(lambda v: f"{angka(v, 1)}%")})
             .rename_axis("Status"))

with tab3:
    st.markdown(f"""
**Unit observasi:** satu pesanan. **Periode:** 1 Januari 2021 sampai 31 Desember 2025.

**Cara menghitung:** penjualan, laba, dan semua grafik memakai pesanan berstatus Completed. Tingkat retur dan batal memakai semua pesanan.
Laba adalah nilai pesanan dikurangi biaya produk dan ongkos kirim.

**Privasi:** nama, kode, kota, kode pos, dan ulasan pelanggan tidak disertakan di dashboard ini.

**Keterbatasan:** dataset menunjukkan ciri data simulasi, sehingga temuannya tidak dapat digeneralisasi ke pasar nyata.
Nilai uang dianggap dalam USD. Korelasi pada grafik 4 tidak membuktikan sebab akibat.

**Sumber:** [{SUMBER}]({SUMBER})
""")
    with st.container(border=True):
        st.markdown("**Contoh data (100 baris pertama sesuai filter)**")
        st.dataframe(semua.head(100), hide_index=True, width="stretch",
                     column_config={"order_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                    "tahun": st.column_config.NumberColumn(format="%d")})
