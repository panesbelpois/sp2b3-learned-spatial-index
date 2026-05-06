import json
import psycopg2
from kafka import KafkaConsumer

# 1. Koneksi ke PostgreSQL (Port 5433)
conn = psycopg2.connect(
    host="localhost",
    port="5433",
    database="sp2b3_db",
    user="admin",
    password="mbdpassword"
)
cursor = conn.cursor()

# 2. Koneksi ke Kafka untuk membaca data
consumer = KafkaConsumer(
    'sensor_stream',
    bootstrap_servers=['localhost:9092'],
    value_deserializer=lambda x: json.loads(x.decode('utf-8')),
    auto_offset_reset='latest'
)

print("Menunggu aliran data banjir bandang dari Kafka...")

# 3. Proses streaming terus-menerus
for message in consumer:
    data = message.value
    
    # Query untuk insert data (Generate reading_id otomatis)
    query = """
        INSERT INTO Sensor_Readings 
        (reading_id, node_id, timestamp, debit_air, curah_hujan, geohash_idx, payload) 
        VALUES (
            COALESCE((SELECT MAX(reading_id) FROM Sensor_Readings), 0) + 1, 
            %s, %s, %s, %s, %s, %s
        )
    """
    
    cursor.execute(query, (
        data['node_id'], 
        data['timestamp'], 
        data['debit_air'], 
        data['curah_hujan'], 
        data['geohash_idx'],
        json.dumps(data['payload'])
    ))
    conn.commit()
    print(f"Data node {data['node_id']} berhasil disimpan ke Database!")