🔐 Face UPI Payment System

A Python-based desktop application that uses face recognition to authenticate users and generate their UPI QR codes for digital payments.

This project combines DeepFace (FaceNet model) for face recognition, MySQL for storing user data, Tkinter for GUI prompts, and qrcode for QR generation.

🚀 Features

✅ Register new users with their face + UPI ID
✅ Store face encodings securely in MySQL
✅ Face recognition authentication with DeepFace
✅ Generate and display UPI QR codes for payments
✅ Works fully offline except for UPI payment apps
✅ Simple Tkinter-based GUI popups

🛠️ Tech Stack

Python 3.9+

OpenCV – face capture

DeepFace (FaceNet) – face recognition & embeddings

MySQL – database for users

Tkinter – GUI interface

qrcode + PIL – UPI QR generation

📂 Database Setup

Run the following SQL commands in your MySQL server:

CREATE DATABASE face_upi_system;
USE face_upi_system;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    upi_id VARCHAR(100) NOT NULL,
    face_encoding BLOB NOT NULL,
    registration_date DATETIME
);

⚙️ Installation

Clone the repo:

git clone https://github.com/your-username/face-upi-system.git
cd face-upi-system


Install dependencies:

pip install opencv-python deepface mysql-connector-python qrcode[pil] pillow numpy


Update database config inside the code if needed:

self.db = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_mysql_password',
    'database': 'face_upi_system'
}


Run the program:

python main.py

📸 Workflow

Capture Face:

Opens webcam

Detects and captures user face

Authenticate / Register:

If face is found → Fetch UPI ID from database

If new → Register user with name + UPI ID

Generate UPI QR:

Creates QR code with UPI ID

Shows Tkinter window with QR image (scan to pay)

👥 Example Use Case

Hostel / Canteen payments – Pay instantly with face recognition.

Shops & Cafeterias – Fast UPI billing without typing UPI IDs.

Personal wallet system – Store UPI IDs securely with biometric login.

⚠️ Security Notes

UPI QR is generated locally (safe).

Face encodings are stored as BLOBs in MySQL.

Use a strong MySQL password in production.

📜 License

This project is licensed under the MIT License – free to use and modify.