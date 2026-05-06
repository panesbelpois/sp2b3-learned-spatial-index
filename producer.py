import time
import json
import random
from datetime import datetime
from kafka import KafkaProducer

# Inisialisasi koneksi ke Kafka
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

print("Memulai simulasi sensor SP2B3...")

while True:
    # Membuat data dummy
    data = {
        "node_id": random.choice([1, 2]),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "debit_air": round(random.uniform(0.5, 8.0), 2),
        "curah_hujan": round(random.uniform(0.0, 150.0), 2),
        "geohash_idx": "qqx1", # Dummy nilai geohash
        "payload": {"status_baterai": "98%", "koneksi": "stabil"}
    }
    
    # Mengirim data ke topik 'sensor_stream' di Kafka
    producer.send('sensor_stream', data)
    print(f"Pesan dikirim: {data}")
    
    # Jeda 2 detik sebelum mengirim data berikutnya
    time.sleep(2)