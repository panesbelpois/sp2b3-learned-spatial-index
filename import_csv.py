import pandas as pd
import psycopg2
import json

print("Membaca dataset CSV...")
# Baca file CSV (pastikan nama file-nya benar)
df = pd.read_csv('flood_dataset_classification (1).csv')

# Bikin dummy node_id untuk setiap baris agar gampang dimasukkan
# (Di dunia nyata, 1 sensor bisa punya banyak baris data, tapi untuk benchmark kita buat unik per baris)
df['node_id'] = range(100, 100 + len(df))

print("Terhubung ke PostgreSQL...")
conn = psycopg2.connect(
    host="localhost",
    port="5433",
    database="sp2b3_db",
    user="admin",
    password="mbdpassword"
)
cursor = conn.cursor()

print("Mulai memigrasikan 6.237 baris data ke tabel...")

for index, row in df.iterrows():
    node_id = int(row['node_id'])
    lat = float(row['Latitude'])
    lon = float(row['Longitude'])
    rainfall = float(row['Rainfall'])
    elevation = float(row['Elevation'])
    slope = float(row['Slope'])
    occured = int(row['occured'])
    
    # 1. Insert ke tabel Sensor_Nodes (Titik Koordinat)
    cursor.execute("""
        INSERT INTO Sensor_Nodes (node_id, nama_alat, tipe_sensor, geom) 
        VALUES (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
        ON CONFLICT (node_id) DO NOTHING;
    """, (node_id, f"Sensor_{node_id}", "AWS Histori", lon, lat))
    
    # 2. Insert ke tabel Sensor_Readings (Data Time-Series)
    # Fitur Elevation, Slope, dan occured dimasukkan ke dalam kolom JSONB (Payload)
    payload_data = json.dumps({
        "elevation": elevation, 
        "slope": slope, 
        "occured": occured,
        "total_deaths": row['Total Deaths']
    })
    
    cursor.execute("""
        INSERT INTO Sensor_Readings 
        (reading_id, node_id, timestamp, curah_hujan, payload) 
        VALUES (
            COALESCE((SELECT MAX(reading_id) FROM Sensor_Readings), 0) + 1, 
            %s, NOW() - (random() * interval '30 days'), %s, %s
        )
    """, (node_id, rainfall, payload_data))

# Simpan semua perubahan
conn.commit()
print("SELESAI! Seluruh data CSV berhasil di-import ke PostgreSQL SP2B3.")

cursor.close()
conn.close()