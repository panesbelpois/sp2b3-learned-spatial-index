import pandas as pd
import psycopg2
import pickle
import time

# 1. Buka dan "cairkan" otak AI yang tadi kita simpan
with open('slbrin_model.pkl', 'rb') as f:
    slbrin_model = pickle.load(f)

# Koordinat rawan banjir yang mau kita cari (kita ambil sampel dari dataset)
target_lon = 139.692
target_lat = 35.6897

print(f"Mencari data cuaca di wilayah (Lon: {target_lon}, Lat: {target_lat})\n")

# ========================================================
# CARA 1: PENCARIAN TRADISIONAL (Mencari di dalam Database)
# ========================================================
start_time = time.time()

conn = psycopg2.connect(host="localhost", port="5433", database="sp2b3_db", user="admin", password="mbdpassword")
cursor = conn.cursor()

# Database harus memindai tabel untuk mencari koordinat yang cocok
cursor.execute("""
    SELECT node_id FROM Sensor_Nodes 
    WHERE ST_X(geom) = %s AND ST_Y(geom) = %s;
""", (target_lon, target_lat))
result_db = cursor.fetchone()

db_time = (time.time() - start_time) * 1000 # Jadikan milidetik (ms)
print(f"Cara Konvensional (PostgreSQL)  : Ketemu Node ID {result_db[0]} dalam waktu {db_time:.2f} ms")

# ========================================================
# CARA 2: PENCARIAN SLBRIN (Memakai Model .pkl)
# ========================================================
start_time = time.time()

# AI langsung menebak posisi baris/bloknya tanpa harus geledah database!
pred_pos = slbrin_model.predict([[target_lon, target_lat]])

slbrin_time = (time.time() - start_time) * 1000 # Jadikan milidetik (ms)
print(f"Cara Learned Index (SLBRIN)     : Ketemu posisi blok ke-{int(pred_pos[0])} dalam waktu {slbrin_time:.2f} ms")

conn.close()

# Kesimpulan
print(f"\nKesimpulan: SLBRIN {(db_time/slbrin_time):.1f}x lebih cepat!")