import psycopg2
import pickle
import time
import random
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")

print("Menyiapkan Pengujian Benchmark...")

# 1. Load Model SLBRIN
with open('slbrin_model.pkl', 'rb') as f:
    slbrin_model = pickle.load(f)

# 2. Koneksi Database
conn = psycopg2.connect(host="localhost", port="5433", database="sp2b3_db", user="admin", password="mbdpassword")
cursor = conn.cursor()

# 3. Ambil 100 sampel koordinat acak dari database untuk bahan tes
cursor.execute("SELECT ST_X(geom), ST_Y(geom) FROM Sensor_Nodes WHERE node_id >= 100 ORDER BY RANDOM() LIMIT 100;")
test_points = cursor.fetchall()

print(f"Mulai menembakkan kueri pencarian ke {len(test_points)} titik lokasi...\n")

# ==========================================
# SKENARIO 1: TRADISIONAL (PostgreSQL Bawaan)
# ==========================================
db_times = []
for lon, lat in test_points:
    start_time = time.time()
    cursor.execute("""
        SELECT node_id FROM Sensor_Nodes 
        WHERE ST_X(geom) = %s AND ST_Y(geom) = %s;
    """, (lon, lat))
    result = cursor.fetchone()
    db_times.append((time.time() - start_time) * 1000)

avg_db_time = sum(db_times) / len(db_times)

# ==========================================
# SKENARIO 2: LEARNED INDEX (SLBRIN)
# ==========================================
slbrin_times = []
for lon, lat in test_points:
    start_time = time.time()
    # Prediksi posisi
    pred_pos = int(slbrin_model.predict([[lon, lat]])[0])
    # Ambil langsung dengan OFFSET
    cursor.execute(f"""
        SELECT node_id FROM Sensor_Nodes 
        WHERE node_id >= 100
        ORDER BY ST_X(geom), ST_Y(geom)
        LIMIT 1 OFFSET {pred_pos};
    """)
    result = cursor.fetchone()
    slbrin_times.append((time.time() - start_time) * 1000)

avg_slbrin_time = sum(slbrin_times) / len(slbrin_times)

conn.close()

# ==========================================
# HASIL DAN PEMBUATAN GRAFIK
# ==========================================
speedup = avg_db_time / avg_slbrin_time

print("================ HASIL BENCHMARK ================")
print(f"Rata-rata Latensi PostgreSQL (Biasa): {avg_db_time:.3f} ms")
print(f"Rata-rata Latensi SLBRIN (AI)       : {avg_slbrin_time:.3f} ms")
print(f"Kecepatan Peningkatan (Speedup)     : {speedup:.1f}x LEBIH CEPAT!")
print("=================================================")

# Membuat Grafik Batang (Bar Chart)
labels = ['PostgreSQL (Konvensional)', 'SLBRIN (Learned Index)']
times = [avg_db_time, avg_slbrin_time]
colors = ['#e74c3c', '#2ecc71']

plt.figure(figsize=(8, 5))
bars = plt.bar(labels, times, color=colors, width=0.5)

# Menambahkan angka di atas batang
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + (max(times)*0.02), f'{yval:.3f} ms', ha='center', va='bottom', fontweight='bold')

plt.title('Perbandingan Latensi Pencarian Spasial (100 Kueri)', fontsize=14, pad=15)
plt.ylabel('Rata-rata Waktu Eksekusi (Milidetik)', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Simpan grafiknya sebagai gambar PNG
plt.savefig('benchmark_result.png', bbox_inches='tight')
print("\n[INFO] Grafik hasil pengujian telah disimpan sebagai 'benchmark_result.png' di folder proyekmu.")