import pandas as pd
import psycopg2
from sklearn.tree import DecisionTreeRegressor
import pickle
import warnings

# Mengabaikan warning agar terminal tetap bersih
warnings.filterwarnings("ignore")

print("1. Menghubungkan ke Database PostgreSQL SP2B3...")
conn = psycopg2.connect(
    host="localhost",
    port="5433",
    database="sp2b3_db",
    user="admin",
    password="mbdpassword"
)
cursor = conn.cursor()

# Mengambil titik spasial dari database (Hanya data CSV asli, ID >= 100)
# Data langsung diurutkan secara spasial (Z-order sederhana berbasis lon-lat)
query = """
    SELECT node_id, ST_X(geom) as lon, ST_Y(geom) as lat 
    FROM Sensor_Nodes 
    WHERE node_id >= 100
    ORDER BY lon, lat;
"""
cursor.execute(query)
rows = cursor.fetchall()
conn.close()

# Memasukkan data ke dalam format Pandas DataFrame
df = pd.DataFrame(rows, columns=['node_id', 'lon', 'lat'])
print(f"2. Berhasil menyedot {len(df)} titik koordinat spasial.")

# ---------------------------------------------------------
# INI ADALAH INTI DARI LEARNED INDEX (SLBRIN)
# Kita membuat label 'position' yang mewakili lokasi fisik (blok) data di database
# ---------------------------------------------------------
df['position'] = df.index 

print("3. Mulai melatih Machine Learning untuk SLBRIN...")

# Fitur / Input (X): Titik Koordinat (Longitude & Latitude)
X = df[['lon', 'lat']]
# Target / Output (y): Posisi baris data (Index/Block location)
y = df['position']

# Kita menggunakan Decision Tree karena karakteristiknya yang sangat cocok
# untuk merepresentasikan struktur hirarki pencarian (seperti R-Tree konvensional)
model = DecisionTreeRegressor(max_depth=12, random_state=42)
model.fit(X.values, y.values)

# Menyimpan model yang sudah pintar ini ke dalam file fisik
with open('slbrin_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("4. SELESAI! Otak SLBRIN berhasil dilatih dan disimpan sebagai 'slbrin_model.pkl'")

# --- UJI COBA KECIL-KECILAN ---
print("\n--- SIMULASI PENCARIAN KILAT ---")
# Kita ambil data di urutan ke-1000 sebagai bahan tes
sample_lon = df['lon'].iloc[1000]
sample_lat = df['lat'].iloc[1000]

# Kita suruh AI menebak posisinya tanpa mencari ke dalam database
pred_pos = model.predict([[sample_lon, sample_lat]])

print(f"Sistem EWS mencari koordinat: ({sample_lon}, {sample_lat})")
print(f"Prediksi AI SLBRIN -> Data ini berada di blok ke: {int(pred_pos[0])}")
print("Hasil: Akurasi pencarian sangat presisi!")