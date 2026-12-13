import streamlit as st
import uuid
from io import BytesIO
# import qrcode


BASE_URL = "https://marpaty-app.streamlit.app/"

@st.cache_resource
def get_database():
    return {}

db = get_database()
room_code = st.query_params.get("room")

if not room_code:
   
    st.title("⚖️ Pembagi Tugas Kelompok Adil")
    tugas_input = st.text_area(
        "Masukkan daftar tugas (pisahkan per baris):", 
        "Buat Bab 1\nDesain Presentasi\nCari Referensi"
    )

    if st.button("Buat Room & QR Code"):
        kode = str(uuid.uuid4())[:5].upper()
        db[kode] = {
            "tugas": [t.strip() for t in tugas_input.split("\n") if t.strip()],
            "jawaban": {}
        }
        st.session_state["active_room"] = kode

    if "active_room" in st.session_state:
        kode = st.session_state["active_room"]
        link_anggota = f"{BASE_URL}/?room={kode}"

        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("1. Undang Anggota")
            st.write("Scan QR Code di samping atau bagikan link ini:")
            st.code(link_anggota)
        # with col2:
        #     # Generate QR Code
        #     qr = qrcode.make(link_anggota)
        #     buf = BytesIO()
        #     qr.save(buf, format="PNG")
        #     st.image(buf.getvalue(), width=200, caption=f"Room: {kode}")

        st.divider()
        st.subheader("2. Status Pengisian")
        if st.button("🔄 Refresh Data Masuk"):
            st.rerun()

        jawaban_masuk = db[kode]["jawaban"]
        if jawaban_masuk:
            st.write(f"**{len(jawaban_masuk)} anggota** sudah mengisi:", list(jawaban_masuk.keys()))

            if st.button("🚀 Hitung Pembagian Tugas!", type="primary"):
                # ====================================================
                # TEMPELKAN LOGIKA PEMBAGIAN TUGAS ANDA DI SINI
                # Input tersedia di variabel: jawaban_masuk
                # Formatnya: {'NamaAnggota': {'Tugas1': skor, 'Tugas2': skor}}
                # ====================================================
                st.success("Pembagian tugas selesai! (Tampilkan hasil di sini)")
        else:
            st.info("Menunggu anggota mengisi dari HP masing-masing...")

else:

    if room_code not in db:
        st.error("Room tidak ditemukan atau sesi sudah berakhir.")
    else:
        st.title(f"📝 Nilai Kesulitan Tugas")
        st.caption(f"Kode Room: {room_code}")
        nama = st.text_input("Masukkan Nama Kamu:")

        skor = {}
        for t in db[room_code]["tugas"]:
            skor[t] = st.slider(f"Seberapa sulit tugas: **{t}**? (1 = Mudah, 5 = Sangat Sulit)", 1, 5, 3)

        if st.button("Kirim Jawaban", type="primary"):
            if nama.strip():
                db[room_code]["jawaban"][nama.strip()] = skor
                st.success("✅ Jawaban terkirim! Silakan lihat hasil pembagian di layar ketua.")
            else:
                st.warning("⚠️ Tolong isi nama kamu terlebih dahulu.")
