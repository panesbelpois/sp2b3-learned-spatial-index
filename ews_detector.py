import pandas as pd
import psycopg2
import pickle
import json
import warnings

warnings.filterwarnings("ignore")

print("=====================================================")
print(" SP2B3 - SISTEM PERINGATAN DINI BANJIR BANDANG Cerdas")
print("=====================================================\n")

# 1. Load Otak AI
with open('slbrin_model.pkl', 'rb') as f:
    slbrin_model = pickle.load(f)

# 2. Skenario: Sensor BMKG melaporkan anomali cuaca di titik ini
# (Ini adalah koordinat asli dari datasetmu yang statusnya banjir)
target_lon = -0.2995
target_lat = 52.6717

print(f"📡 Laporan Masuk: Cuaca ekstrem di wilayah (Lon: {target_lon}, Lat: {target_lat})")
print("⚡ SLBRIN sedang mencari riwayat data wilayah tersebut...\n")

# 3. AI Menebak Posisi Blok Data
pred_pos = int(slbrin_model.predict([[target_lon, target_lat]])[0])

# 4. Tarik data dari Lemari Arsip (PostgreSQL)
conn = psycopg2.connect(host="localhost", port="5433", database="sp2b3_db", user="admin", password="mbdpassword")
cursor = conn.cursor()

# Kita ambil ID sensor dan data cuaca di urutan blok hasil tebakan AI
# (Menggunakan trik OFFSET karena AI menebak nomor indeks/barisnya)
cursor.execute(f"""
    SELECT n.node_id, r.curah_hujan, r.payload 
    FROM Sensor_Nodes n
    JOIN Sensor_Readings r ON n.node_id = r.node_id
    WHERE n.node_id >= 100
    ORDER BY ST_X(n.geom), ST_Y(n.geom)
    LIMIT 1 OFFSET {pred_pos};
""")
result = cursor.fetchone()
conn.close()

# 5. Evaluasi Keputusan EWS
if result:
    node_id, curah_hujan, payload = result
    elevasi = payload.get('elevation', 0)
    kemiringan = payload.get('slope', 0)
    status_banjir = payload.get('occured', 0)
    
    print("-----------------------------------------------------")
    print(f"✅ Data Ditemukan di Node ID: {node_id}")
    print(f"🌧️ Curah Hujan  : {curah_hujan} mm")
    print(f"⛰️ Elevasi      : {elevasi} mdpl")
    print(f"📉 Kemiringan   : {kemiringan} derajat")
    print("-----------------------------------------------------")
    
    if status_banjir == 1:
        print("🚨 KESIMPULAN: STATUS AWAS! POTENSI BANJIR BANDANG SANGAT TINGGI!")
        print("🚨 SEGERA LAKUKAN EVAKUASI WARGA!")
    else:
        print("🟢 KESIMPULAN: STATUS AMAN. Debit air masih dalam batas normal.")
else:
    print("Data tidak ditemukan di database.")