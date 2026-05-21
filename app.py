from flask import Flask, request
from deepface import DeepFace
from supabase import create_client

import cv2
import numpy as np
import datetime
import os
import csv

# ================= FLASK =================
app = Flask(__name__)

# ================= FOLDER =================
SAVE_FOLDER = "uploads"
DB_FOLDER = "faces"

CSV_FILE = "attendance.csv"

# ================= BUAT FOLDER =================
if not os.path.exists(SAVE_FOLDER):
    os.makedirs(SAVE_FOLDER)

# ================= BUAT CSV =================
if not os.path.exists(CSV_FILE):

    with open(CSV_FILE, mode='w', newline='') as file:

        writer = csv.writer(file)

        writer.writerow(["Nama", "Waktu", "Tanggal"])

# ================= SUPABASE =================
SUPABASE_URL = "https://filpxlbzeallnqawjqbe.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZpbHB4bGJ6ZWFsbG5xYXdqcWJlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzkyNzYzODAsImV4cCI6MjA5NDg1MjM4MH0.XoGPWrU4qg4DyI1g6A7pAKzkV0pFyfCosYP645JKY7AU"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ================= HOME =================
@app.route('/')
def home():
    return "Server Face Recognition Aktif 🚀"

# ================= UPLOAD =================
@app.route('/upload', methods=['POST'])
def upload():

    # ================= AMBIL DATA FOTO =================
    file_bytes = np.frombuffer(request.data, np.uint8)

    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if img is None:
        return "Gagal decode gambar", 400

    # ================= NAMA FILE =================
    filename = datetime.datetime.now().strftime("%Y%m%d_%H%M%S.jpg")

    filepath = os.path.join(SAVE_FOLDER, filename)

    # ================= SIMPAN FOTO =================
    cv2.imwrite(filepath, img)

    try:

        # ================= FACE RECOGNITION =================
        result = DeepFace.find(
            img_path=filepath,
            db_path=DB_FOLDER,
            enforce_detection=False
        )

        # ================= CEK HASIL =================
        if len(result[0]) > 0:

            identity = result[0]['identity'][0]

            name = os.path.basename(identity).split('.')[0]

            # ================= WAKTU =================
            now = datetime.datetime.now()

            waktu = now.strftime("%H:%M:%S")

            tanggal = now.strftime("%d-%m-%Y")

            # ================= SIMPAN CSV =================
            with open(CSV_FILE, mode='a', newline='') as file:

                writer = csv.writer(file)

                writer.writerow([name, waktu, tanggal])

            print("CSV tersimpan")

            # ================= SIMPAN SUPABASE =================
            data = {
                "name": name,
                "time": waktu,
                "date": tanggal
            }

            supabase.table("attendance").insert(data).execute()

            print("Data masuk Supabase")

            # ================= RESPONSE =================
            print(f"Wajah dikenali: {name}")

            return f"Absensi berhasil: {name}"

        else:

            return "Wajah tidak dikenal"

    except Exception as e:

        print(e)

        return "Error recognition"

# ================= RUN SERVER =================
if __name__ == '__main__':

    app.run(host='0.0.0.0', port=5000)