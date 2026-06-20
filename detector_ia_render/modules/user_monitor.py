"""
Módulo de monitoreo emocional diario.
Objetivo: Registrar datos del usuario al menos una vez al día durante 30 días consecutivos.
"""

import json
import os
from datetime import datetime, date, timedelta
from typing import Optional


DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


class UserMonitor:
    """Gestiona el historial de bienestar emocional del usuario."""

    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        os.makedirs(DATA_DIR, exist_ok=True)
        self.db_path = os.path.join(DATA_DIR, f"user_{user_id}.json")
        self._data = self._load()

    # ── Persistencia ────────────────────────────────────────────────────────────

    def _load(self) -> dict:
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {"user_id": self.user_id, "entries": [], "profile": {}}

    def _save(self):
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    # ── API pública ─────────────────────────────────────────────────────────────

    def log_entry(self, analysis_result: dict, mood_score: Optional[int] = None,
                  notes: str = "") -> dict:
        """Registra una entrada de bienestar emocional."""
        entry = {
            "id": len(self._data["entries"]) + 1,
            "date": date.today().isoformat(),
            "time": datetime.now().strftime("%H:%M"),
            "emotion": analysis_result.get("primary_emotion", "neutral"),
            "overall_score": analysis_result.get("overall_score", 0.5),
            "risk_level": analysis_result.get("risk_level", "bajo"),
            "text_snippet": analysis_result.get("text", "")[:100],
            "mood_score": mood_score,  # 1-10 escala subjetiva
            "notes": notes,
            "recommendations": analysis_result.get("recommendations", []),
        }
        self._data["entries"].append(entry)
        self._save()
        return entry

    def get_today_entries(self) -> list[dict]:
        today = date.today().isoformat()
        return [e for e in self._data["entries"] if e["date"] == today]

    def get_streak(self) -> int:
        """Días consecutivos con al menos una entrada."""
        if not self._data["entries"]:
            return 0
        dates = sorted({e["date"] for e in self._data["entries"]}, reverse=True)
        streak = 0
        current = date.today()
        for d in dates:
            entry_date = date.fromisoformat(d)
            if (current - entry_date).days <= 1:
                streak += 1
                current = entry_date
            else:
                break
        return streak

    def get_last_n_days(self, n: int = 30) -> list[dict]:
        cutoff = (date.today() - timedelta(days=n)).isoformat()
        return [e for e in self._data["entries"] if e["date"] >= cutoff]

    def get_weekly_summary(self) -> dict:
        entries = self.get_last_n_days(7)
        if not entries:
            return {"message": "Sin datos de la última semana."}

        scores = [e["overall_score"] for e in entries]
        emotions = [e["emotion"] for e in entries]
        risk_levels = [e["risk_level"] for e in entries]

        avg_score = sum(scores) / len(scores)
        dominant_emotion = max(set(emotions), key=emotions.count)
        high_risk_days = sum(1 for r in risk_levels if r == "alto")

        # Tendencia
        mid = len(scores) // 2
        first_half = sum(scores[:mid]) / max(mid, 1)
        second_half = sum(scores[mid:]) / max(len(scores) - mid, 1)
        trend = "mejorando" if second_half > first_half + 0.05 else (
            "empeorando" if second_half < first_half - 0.05 else "estable"
        )

        return {
            "period": "últimos 7 días",
            "total_entries": len(entries),
            "average_score": round(avg_score, 2),
            "dominant_emotion": dominant_emotion,
            "trend": trend,
            "high_risk_days": high_risk_days,
            "streak_days": self.get_streak(),
            "scores_by_day": self._scores_by_day(entries),
        }

    def get_monthly_summary(self) -> dict:
        entries = self.get_last_n_days(30)
        if not entries:
            return {"message": "Sin datos del último mes."}

        unique_days = len({e["date"] for e in entries})
        scores = [e["overall_score"] for e in entries]
        avg = sum(scores) / len(scores)
        emotions = [e["emotion"] for e in entries]

        emotion_distribution = {}
        for em in set(emotions):
            emotion_distribution[em] = round(emotions.count(em) / len(emotions) * 100, 1)

        return {
            "period": "últimos 30 días",
            "days_monitored": unique_days,
            "monitoring_coverage": f"{unique_days}/30 días ({round(unique_days/30*100)}%)",
            "total_entries": len(entries),
            "average_wellbeing": round(avg, 2),
            "emotion_distribution": emotion_distribution,
            "streak": self.get_streak(),
        }

    def check_alerts(self) -> list[str]:
        """Genera alertas basadas en patrones de riesgo."""
        alerts = []
        recent = self.get_last_n_days(3)
        if not recent:
            return alerts

        high_risk_count = sum(1 for e in recent if e["risk_level"] == "alto")
        if high_risk_count >= 2:
            alerts.append("⚠️ Has tenido múltiples días de alto riesgo emocional. Considera consultar a un profesional.")

        scores = [e["overall_score"] for e in recent]
        if all(s < 0.35 for s in scores):
            alerts.append("📉 Tu bienestar emocional ha estado consistentemente bajo. Busca apoyo.")

        streak = self.get_streak()
        if streak == 0:
            alerts.append("📅 No has registrado tu estado emocional hoy. ¡Tu bienestar importa!")
        elif streak >= 7:
            alerts.append(f"🎯 ¡Llevas {streak} días de seguimiento continuo! Excelente hábito.")

        return alerts

    def _scores_by_day(self, entries: list[dict]) -> dict:
        by_day: dict[str, list] = {}
        for e in entries:
            by_day.setdefault(e["date"], []).append(e["overall_score"])
        return {d: round(sum(s) / len(s), 2) for d, s in sorted(by_day.items())}
