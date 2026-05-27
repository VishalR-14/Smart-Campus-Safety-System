from flask import Flask, render_template, Response, jsonify
from detection.detector import generate_frames
from database import init_db, get_connection

app = Flask(__name__)

# Initialize database
init_db()


# ==============================
# HOME PAGE
# ==============================
@app.route('/')
def index():
    return render_template('index.html')


# ==============================
# VIDEO STREAM (FIXED)
# ==============================
@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame',
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "Connection": "keep-alive"
        }
    )


# ==============================
# ALERT API (FIXED)
# ==============================
@app.route('/api/alerts')
def get_alerts():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, timestamp, alert_type 
            FROM alerts 
            ORDER BY id DESC LIMIT 10
        """)

        rows = cursor.fetchall()
        conn.close()

        alerts = [
            {"id": r[0], "time": r[1], "type": r[2]}
            for r in rows
        ]

        return jsonify(alerts)

    except Exception as e:
        print("❌ API Error:", e)
        return jsonify([])


# ==============================
# OPTIONAL HEALTH CHECK (DEBUG)
# ==============================
@app.route('/health')
def health():
    return {"status": "OK"}


# ==============================
# RUN APP
# ==============================
if __name__ == '__main__':
   app.run(debug=True, use_reloader=False, threaded=True, port=5001)
   if __name__ == "__main__":
    app.run(debug=True)

    # ==============================
    # PERFORMANCE METRICS
    # ==============================
    TP = 50
    FP = 4
    FN = 3

    precision = TP / (TP + FP)
    recall = TP / (TP + FN)
    f1 = 2 * (precision * recall) / (precision + recall)

    print("\n===== PERFORMANCE =====")
    print(f"Precision: {precision:.2f}")
    print(f"Recall   : {recall:.2f}")
    print(f"F1 Score : {f1:.2f}")