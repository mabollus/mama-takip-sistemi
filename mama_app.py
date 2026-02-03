import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- Veritabanı Bağlantısı ve Kurulumu ---
def init_db():
    conn = sqlite3.connect('mama_takip.db')
    c = conn.cursor()
    
    # Hammadde Tablosu (GÜNCELLENDİ: Tedarikçi ve Maliyet eklendi)
    c.execute('''CREATE TABLE IF NOT EXISTS hammadde (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tur TEXT,
                    miktar REAL,
                    birim TEXT,
                    tedarikci TEXT,
                    maliyet REAL,
                    tarih DATE,
                    gorsel_yolu TEXT)''')
    
    # Üretim Tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS uretim (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    miktar REAL,
                    tarih DATE)''')
                    
    # İmha Tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS imha (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tur TEXT,
                    miktar REAL,
                    sebep TEXT,
                    tarih DATE)''')
                    
    # Dağıtım Tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS dagitim (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bolge TEXT,
                    miktar REAL,
                    tarih DATE)''')
    conn.commit()
    conn.close()

# Veri Ekleme Fonksiyonu
def veri_ekle(tablo, veriler):
    conn = sqlite3.connect('mama_takip.db')
    c = conn.cursor()
    if tablo == "hammadde":
        # Yeni sütunlara göre güncellendi
        c.execute("INSERT INTO hammadde (tur, miktar, birim, tedarikci, maliyet, tarih, gorsel_yolu) VALUES (?,?,?,?,?,?,?)", veriler)
    elif tablo == "uretim":
        c.execute("INSERT INTO uretim (miktar, tarih) VALUES (?,?)", veriler)
    elif tablo == "imha":
        c.execute("INSERT INTO imha (tur, miktar, sebep, tarih) VALUES (?,?,?,?)", veriler)
    elif tablo == "dagitim":
        c.execute("INSERT INTO dagitim (bolge, miktar, tarih) VALUES (?,?,?)", veriler)
    conn.commit()
    conn.close()
    st.success("Kayıt Başarıyla Eklendi!")

# Veri Çekme Fonksiyonu
def veri_getir(tablo):
    conn = sqlite3.connect('mama_takip.db')
    df = pd.read_sql_query(f"SELECT * FROM {tablo}", conn)
    conn.close()
    return df

# --- Ana Uygulama Arayüzü ---
def main():
    st.set_page_config(page_title="Mama Üretim Takip V2", page_icon="🐾")
    st.title("🐾 Mama Üretim ve Maliyet Takip (V2)")
    
    init_db() 

    menu = ["Ana Sayfa (İstatistik)", "Hammadde Girişi", "Üretim Kaydı", "İmha Kaydı", "Dağıtım/Sevkiyat"]
    secim = st.sidebar.selectbox("Menü", menu)
    
    # --- İSTATİSTİKLER ---
    if secim == "Ana Sayfa (İstatistik)":
        st.header("Genel Durum Paneli")
        
        df_h = veri_getir("hammadde")
        df_u = veri_getir("uretim")
        df_d = veri_getir("dagitim")
        
        col1, col2, col3, col4 = st.columns(4)
        
        toplam_giris = df_h['miktar'].sum() if not df_h.empty else 0
        toplam_maliyet = df_h['maliyet'].sum() if not df_h.empty else 0
        toplam_uretim = df_u['miktar'].sum() if not df_u.empty else 0
        toplam_dagitim = df_d['miktar'].sum() if not df_d.empty else 0
        
        col1.metric("Hammadde Girişi", f"{toplam_giris} kg")
        col2.metric("Toplam Harcama", f"{toplam_maliyet} TL") # YENİ
        col3.metric("Üretilen Mama", f"{toplam_uretim} kg")
        col4.metric("Dağıtılan Mama", f"{toplam_dagitim} kg")
        
        st.subheader("Son Hammadde Alımları")
        if not df_h.empty:
            st.dataframe(df_h[['tarih', 'tur', 'tedarikci', 'miktar', 'maliyet']].tail(5))
        else:
            st.info("Henüz veri girişi yapılmadı.")

    # --- HAMMADDE GİRİŞİ (GÜNCELLENDİ) ---
    elif secim == "Hammadde Girişi":
        st.header("Hammadde ve Maliyet Girişi")
        with st.form("hammadde_form"):
            col_a, col_b = st.columns(2)
            with col_a:
                tur = st.selectbox("Ürün Türü", ["Tavuk", "Balık", "Ekmek", "Ciğer", "Diğer"])
                miktar = st.number_input("Miktar (KG)", min_value=0.1)
            with col_b:
                tedarikci = st.text_input("Tedarikçi / Bağışçı Adı") # YENİ
                maliyet = st.number_input("Toplam Maliyet (TL)", min_value=0.0) # YENİ
            
            birim = "KG"
            tarih = st.date_input("Giriş Tarihi", datetime.now())
            resim = st.file_uploader("Fiş/Ürün Görseli", type=['png', 'jpg'])
            
            resim_adi = resim.name if resim else "Yok"
            
            submit = st.form_submit_button("Stok ve Gider Kaydet")
            if submit:
                veri_ekle("hammadde", (tur, miktar, birim, tedarikci, maliyet, tarih, resim_adi))

    # --- DİĞER BÖLÜMLER (AYNI KALDI) ---
    elif secim == "Üretim Kaydı":
        st.header("Günlük Mama Üretimi")
        with st.form("uretim_form"):
            miktar = st.number_input("Üretilen Mama Miktarı (KG)", min_value=1.0)
            tarih = st.date_input("Üretim Tarihi", datetime.now())
            submit = st.form_submit_button("Üretimi Kaydet")
            if submit:
                veri_ekle("uretim", (miktar, tarih))

    elif secim == "İmha Kaydı":
        st.header("İmha / Fire Kaydı")
        with st.form("imha_form"):
            tur = st.selectbox("İmha Edilen Ürün", ["Tavuk", "Balık", "Ekmek", "Üretilmiş Mama"])
            miktar = st.number_input("Miktar (KG)", min_value=0.1)
            sebep = st.text_area("İmha Sebebi")
            tarih = st.date_input("İmha Tarihi", datetime.now())
            submit = st.form_submit_button("İmha Kaydet")
            if submit:
                veri_ekle("imha", (tur, miktar, sebep, tarih))

    elif secim == "Dağıtım/Sevkiyat":
        st.header("Sevkiyat ve Dağıtım")
        with st.form("dagitim_form"):
            bolge = st.text_input("Bölge / Barınak Adı")
            miktar = st.number_input("Teslim Edilen Miktar (KG)", min_value=1.0)
            tarih = st.date_input("Sevkiyat Tarihi", datetime.now())
            submit = st.form_submit_button("Sevkiyatı Kaydet")
            if submit:
                veri_ekle("dagitim", (bolge, miktar, tarih))

if __name__ == '__main__':
    main()