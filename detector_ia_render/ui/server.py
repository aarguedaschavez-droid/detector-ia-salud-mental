"""
DetectorIA - Salud Mental
Servidor web compatible con Render (y cualquier hosting).
  POST /analyze  -> EmotionAnalyzer + RecommendationEngine
  POST /log      -> UserMonitor.log_entry
  GET  /summary  -> UserMonitor.get_weekly_summary + check_alerts
"""

import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.emotion_analyzer import EmotionAnalyzer
from modules.user_monitor import UserMonitor
from modules.recommendation_engine import RecommendationEngine

# Render asigna el puerto via variable de entorno PORT.
# En local sigue funcionando en el 8765 si no hay esa variable.
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 8765))

analyzer    = EmotionAnalyzer()
monitor     = UserMonitor("demo_user")
recommender = RecommendationEngine()

HTML_PATH = os.path.join(os.path.dirname(__file__), "index.html")


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Mantener logs básicos para Render (aparecen en el dashboard)
        print(f"[{self.command}] {self.path}")

    def _send(self, code, body, content_type="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/" or path == "/index.html":
            try:
                with open(HTML_PATH, "r", encoding="utf-8") as f:
                    html = f.read()
                self._send(200, html, "text/html")
            except FileNotFoundError:
                self._send(404, json.dumps({"error": "index.html no encontrado"}))

        elif path == "/summary":
            summary = monitor.get_weekly_summary()
            alerts  = monitor.check_alerts()
            monthly = monitor.get_monthly_summary()
            self._send(200, json.dumps({
                "weekly":  summary,
                "monthly": monthly,
                "alerts":  alerts,
                "streak":  monitor.get_streak(),
            }, ensure_ascii=False))

        elif path == "/health":
            # Endpoint de health check que Render puede usar
            self._send(200, json.dumps({"status": "ok"}))

        else:
            self._send(404, json.dumps({"error": "Ruta no encontrada"}))

    def do_POST(self):
        path   = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        body   = self.rfile.read(length)

        try:
            payload = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send(400, json.dumps({"error": "JSON inválido"}))
            return

        if path == "/analyze":
            text = payload.get("text", "").strip()
            if not text:
                self._send(400, json.dumps({"error": "Texto vacío"}))
                return
            result = analyzer.analyze(text)
            recs   = recommender.get_recommendations(
                result["primary_emotion"],
                result["risk_level"],
                [r["primary_emotion"] for r in analyzer.history[-5:]],
            )
            self._send(200, json.dumps({**result, "full_recommendations": recs},
                                       ensure_ascii=False))

        elif path == "/log":
            analysis = payload.get("analysis", {})
            mood     = payload.get("mood_score")
            notes    = payload.get("notes", "")
            entry    = monitor.log_entry(analysis, mood, notes)
            self._send(200, json.dumps(entry, ensure_ascii=False))

        else:
            self._send(404, json.dumps({"error": "Ruta no encontrada"}))


def run():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"\n  DetectorIA — Salud Mental")
    print(f"  Escuchando en http://{HOST}:{PORT}")
    print(f"  Presiona Ctrl+C para detener\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Servidor detenido.")
        server.server_close()


if __name__ == "__main__":
    run()
