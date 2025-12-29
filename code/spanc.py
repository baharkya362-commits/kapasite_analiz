import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO

# --- Sayfa Yapılandırması ---
st.set_page_config(page_title="Bahar Kaya - Karar Destek Sistemi", layout="wide")

st.title("🏭 Operasyonel Verimlilik ve Stratejik Planlama Paneli")
st.markdown("Endüstri Mühendisliği Karar Destek Yazılımı")

# --- Yan Panel (Sidebar) ---
st.sidebar.header("📥 Dinamik Veri Girişi")
mod_secimi = st.sidebar.radio("Analiz Kategorisi:", ["Spanç Fabrikası", "Tekstil"], key="master_mode_v3")

with st.sidebar.form(key="master_form_v3"):
    st.subheader("Üretim & Kapasite Verileri")
    
    if mod_secimi == "Spanç Fabrikası":
        t10 = st.number_input("10'luk Spanç Haftalık Talep (Adet)", value=2870, key="t10_v3")
        t20 = st.number_input("20'lik Spanç Haftalık Talep (Adet)", value=1050, key="t20_v3")
        
        st.divider()
        st.write("**📐 Raf & Kapasite Ayarları**")
        raf_sayisi = st.number_input("Mevcut Raf Ünitesi Sayısı", min_value=1, value=10, key="raf_v3")
        kat_sayisi = st.number_input("Raf Başına Bölme (Kat) Sayısı", min_value=1, value=3, key="kat_v3")
        # İSTEDİĞİN ÖZELLİK: Manuel bölme kapasitesi
        bolme_basi_paket = st.number_input("Bir Bölmeye Sığan Paket Sayısı (Manuel)", min_value=1, value=2, key="bolme_p_v3")
        
        st.info("Otoklav Filosu: 4 Büyük + 2 Küçük")
        oto_kap_10 = 30
        oto_kap_20 = 32
        
    else:
        tekstil_urun = st.text_input("Tekstil Grubu Adı", "Cerrahi Nevresim", key="teks_ad_v3")
        t_teks = st.number_input("Haftalık Talep", value=800, key="teks_t_v3")
        yigin_ici = st.number_input("Yığın Başına Adet", value=10, key="teks_y_v3")
        
        st.divider()
        st.write("**📐 Depo Ayarları**")
        raf_sayisi = st.number_input("Mevcut Raf Ünitesi", value=15, key="teks_raf_v3")
        kat_sayisi = st.number_input("Raf Başına Kat", value=3, key="teks_kat_v3")
        bolme_basi_paket = st.number_input("Kat Başına Sığan Ürün", value=5, key="teks_bolme_v3")

    submit = st.form_submit_button("HESAPLA VE GÜNCELLE")

# --- Mühendislik Hesaplama Motoru ---
if submit or 't10' in locals():
    # Toplam Kapasite: Raf x Kat x Bölme Başı Ürün
    toplam_kapasite_hesaplanan = raf_sayisi * kat_sayisi * bolme_basi_paket
    
    if mod_secimi == "Spanç Fabrikası":
        p10 = np.ceil(t10 / 20)
        p20 = np.ceil(t20 / 10)
        toplam_yuk = p10 + p20
        
        # Otoklav Döngüleri
        d10 = np.ceil(p10 / oto_kap_10)
        d20 = np.ceil(p20 / oto_kap_20)
        toplam_dongu = d10 + d20
        
        doluluk = (toplam_yuk / toplam_kapasite_hesaplanan) * 100
        ideal_raf = np.ceil(toplam_yuk / (kat_sayisi * bolme_basi_paket))
        
        # Rapor DataFrame (Görseldeki Formatta)
        report_df = pd.DataFrame({
            "Ürün Tanımı": ["10x10 Spanç (10'lu)", "10x10 Spanç (20'li)", "GENEL TOPLAM"],
            "Haftalık Talep": [t10, t20, t10+t20],
            "Gerekli Büyük Paket": [p10, p20, toplam_yuk],
            "Raf Kapasite (Paket)": [toplam_kapasite_hesaplanan, "-", "-"],
            "Raf Doluluk Oranı (%)": [f"%{doluluk:.1f}", "-", "-"],
            "Gerekli Otoklav Döngüsü": [d10, d20, toplam_dongu]
        })
    else:
        p_teks = np.ceil(t_teks / yigin_ici)
        toplam_yuk = p_teks
        doluluk = (p_teks / toplam_kapasite_hesaplanan) * 100
        ideal_raf = np.ceil(p_teks / (kat_sayisi * bolme_basi_paket))
        
        report_df = pd.DataFrame({
            "Ürün Tanımı": [tekstil_urun],
            "Haftalık Talep": [t_teks],
            "Gereken Yığın": [p_teks],
            "Kapasite": [toplam_kapasite_hesaplanan],
            "Doluluk (%)": [f"%{doluluk:.1f}"]
        })

    # --- Görsel Dashboard ---
    m1, m2, m3 = st.columns(3)
    m1.metric("Toplam Üretim Yükü", f"{int(toplam_yuk)} Paket")
    m2.metric("Sistem Kapasitesi", f"{int(toplam_kapasite_hesaplanan)} Paket")
    m3.metric("Kapasite Kullanımı", f"%{doluluk:.1f}", 
              delta=f"{doluluk-100:.1f}%" if doluluk > 100 else None, 
              delta_color="inverse")

    st.divider()
    
    col_g, col_t = st.columns([2, 1])
    
    with col_g:
        st.subheader("📊 Kapasite Darboğaz Analizi")
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(["Gereken Paket Hacmi"], [toplam_yuk], color='#3498db', label='Üretim Yükü')
        ax.axhline(y=toplam_kapasite_hesaplanan, color='#e74c3c', linestyle='--', linewidth=3, 
                   label=f'Mevcut Limit ({toplam_kapasite_hesaplanan} Paket)')
        ax.set_ylabel("Adet")
        ax.legend()
        st.pyplot(fig)
        
    with col_t:
        st.subheader("💡 Mühendislik Tavsiyesi")
        if doluluk > 100:
            st.error(f"Sistem Kapasite Sınırında! Mevcut {raf_sayisi} raf yetersiz.")
            st.write(f"🎯 **Öneri:** Mevcut talebi karşılamak için bu yapılandırmada en az **{int(ideal_raf)}** raf ünitesine ihtiyaç var.")
        else:
            st.success("Sistem Kapasite Dahilinde. Operasyon sürdürülebilir.")

    st.subheader("📋 Detaylı Analiz Tablosu")
    st.dataframe(report_df, use_container_width=True)

    # Excel Raporlama
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        report_df.to_excel(writer, index=False, sheet_name='Operasyonel_Rapor')
    
    st.download_button(
        label="📥 Profesyonel Excel Raporu İndir",
        data=output.getvalue(),
        file_name=f"bahar_kaya_{mod_secimi.lower()}_analizi.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )