"""
Izuna - AI Chatbot by MIRZA (versi Flask/Python)
==================================================

PERUBAHAN PENTING:
Sekarang API key Gemini disimpan di SISI SERVER (di file ini), bukan
diminta lewat popup di browser. Jadi begitu server dijalankan, langsung
bisa dipakai chat tanpa login/masukkan key dulu.

CARA ISI API KEY (pilih salah satu):
1. (Direkomendasikan) Set environment variable sebelum menjalankan:
     export GEMINI_API_KEY="key_kamu_di_sini"
2. Atau paling gampang di Pydroid3: langsung ganti nilai
     DEFAULT_API_KEY di bawah ini dengan key kamu.

CATATAN KEAMANAN:
Karena key ditulis di file ini, JANGAN upload/bagikan file app.py ini
ke orang lain atau ke internet (GitHub publik dll), karena key kamu ikut
terbawa.

Cara pakai:
1. pip install flask requests   (lewat menu Pip di Pydroid3)
2. Jalankan file ini (tombol Run di Pydroid3)
3. Buka browser di HP, akses: http://127.0.0.1:5000
4. Langsung chat, tidak perlu masukkan API key lagi
"""

import os
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

# ==== ISI API KEY GEMINI KAMU DI SINI (kalau tidak pakai environment variable) ====
DEFAULT_API_KEY = "PASTE_GEMINI_API_KEY_KAMU_DI_SINI"

API_KEY = os.environ.get("GEMINI_API_KEY", DEFAULT_API_KEY)
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    if not API_KEY or API_KEY == "PASTE_GEMINI_API_KEY_KAMU_DI_SINI":
        return jsonify({
            "error": "API key belum diisi. Buka app.py, isi DEFAULT_API_KEY "
                     "dengan Gemini API key kamu, lalu jalankan ulang server."
        }), 400

    data = request.get_json(silent=True) or {}
    history = data.get("history", [])

    if not history:
        return jsonify({"error": "Tidak ada pesan yang dikirim."}), 400

    url = f"{API_BASE}/{GEMINI_MODEL}:generateContent?key={API_KEY}"

    try:
        resp = requests.post(url, json={"contents": history}, timeout=60)
        payload = resp.json()
    except Exception as e:
        return jsonify({"error": f"Gagal menghubungi Gemini API: {e}"}), 502

    if resp.status_code != 200:
        err_msg = payload.get("error", {}).get("message", f"HTTP {resp.status_code}")
        return jsonify({"error": err_msg}), resp.status_code

    try:
        reply_text = payload["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        return jsonify({"error": "Format respons tidak terduga dari Gemini API."}), 502

    return jsonify({"reply": reply_text})


if __name__ == "__main__":
    print("=" * 50)
    print(" Izuna server berjalan.")
    print(f" Model aktif: {GEMINI_MODEL}")
    if API_KEY == "PASTE_GEMINI_API_KEY_KAMU_DI_SINI":
        print(" PERINGATAN: API key belum diisi! Edit DEFAULT_API_KEY di app.py")
    print(" Buka browser dan akses: http://127.0.0.1:5000")
    print(" Tekan CTRL+C atau Stop di Pydroid3 untuk menghentikan.")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=False)
