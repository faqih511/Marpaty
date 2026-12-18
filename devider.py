import pulp

def siapkan_daftar_tugas(tugas_list: list[str], jawaban: dict[str, dict[str, int]], default_skor: int = 3) -> list[dict]:
    anggota_list = list(jawaban.keys())
    daftar_tugas = []

    for nama_tugas in tugas_list:
        skor_per_anggota = {
            nama: jawaban[nama].get(nama_tugas, default_skor)
            for nama in anggota_list
        }
        daftar_tugas.append({
            "nama": nama_tugas,
            "skor": skor_per_anggota
        })

    return daftar_tugas

def bagi_tugas_adil(anggota, daftar_tugas, min_tugas_per_orang=1, max_tugas_per_orang=None):
    jumlah_tugas = len(daftar_tugas)
    if max_tugas_per_orang is None:
        max_tugas_per_orang = jumlah_tugas
   
    prob = pulp.LpProblem("Pembagian_Tugas_Adil", pulp.LpMinimize)

    x = prob.add_variable_dict(
        "assign",
        (range(jumlah_tugas), anggota),
        cat="Binary"
    )

    beban_tertinggi = prob.add_variable("beban_tertinggi", lowBound=0)

    total_kesusahan_semua = pulp.lpSum(
        x[i, nama] * daftar_tugas[i]["skor"][nama]
        for i in range(jumlah_tugas) for nama in anggota
    )
    prob += (beban_tertinggi * 100) + total_kesusahan_semua

    for i in range(jumlah_tugas):
        prob += pulp.lpSum(x[i, nama] for nama in anggota) == 1

    for nama in anggota:
        beban_anggota = pulp.lpSum(
            x[i, nama] * daftar_tugas[i]["skor"][nama] for i in range(jumlah_tugas)
        )
        prob += beban_anggota <= beban_tertinggi

    for nama in anggota:
        jumlah_tugas_anggota = pulp.lpSum(x[i, nama] for i in range(jumlah_tugas))
        prob += jumlah_tugas_anggota >= min_tugas_per_orang
        prob += jumlah_tugas_anggota <= max_tugas_per_orang

  
    stats = prob.solve(pulp.COIN_CMD(msg=False))

    if stats.status != pulp.LpSolveStatus.Optimal:
        raise ValueError(f"Solusi optimal tidak ditemukan. Status: {stats.status_str}")

    hasil = {nama: {"tugas": [], "total_beban": 0} for nama in anggota}
    for i in range(jumlah_tugas):
        for nama in anggota:
            if pulp.value(x[i, nama]) == 1:
                skor = daftar_tugas[i]["skor"][nama]
                hasil[nama]["tugas"].append({"nama": daftar_tugas[i]["nama"], "skor": skor})
                hasil[nama]["total_beban"] += skor

    return hasil

anggota_kelompok = ["Andi", "Budi", "Citra"]
tugas_kelompok = [
    {"nama": "Buat Backend API", "skor": {"Andi": 5, "Budi": 2, "Citra": 8}},
    {"nama": "Desain Database", "skor": {"Andi": 4, "Budi": 4, "Citra": 6}},
    {"nama": "Desain UI/UX", "skor": {"Andi": 4, "Budi": 7, "Citra": 2}},
    {"nama": "Buat Slide Presentasi", "skor": {"Andi": 3, "Budi": 7, "Citra": 7}},
    {"nama": "Tulis Laporan Akhir", "skor": {"Andi": 8, "Budi": 8, "Citra": 2}},
    {"nama": "Testing & Dokumentasi", "skor": {"Andi": 7, "Budi": 6, "Citra": 8}},
]




if __name__ == "__main__":

    pembagian = bagi_tugas_adil(anggota_kelompok, tugas_kelompok, min_tugas_per_orang=1, max_tugas_per_orang=3)


    for nama, data in pembagian.items():
        print(f"\n{nama}:")
        for t in data["tugas"]:
           print(f"  - {t['nama']}")
