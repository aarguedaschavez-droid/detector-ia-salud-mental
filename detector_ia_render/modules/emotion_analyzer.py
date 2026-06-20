"""
Módulo de análisis de emociones mediante NLP y léxico ponderado.
Objetivo: Detectar patrones emocionales en texto con precisión >= 85%.
"""

import re
from datetime import datetime
from typing import Optional

from modules.style_analyzer import StyleAnalyzer


# ── Léxico de emociones (español) ──────────────────────────────────────────────
EMOTION_LEXICON = {
    "alegría": {
        "keywords": [
            "feliz", "alegre", "contento", "emocionado", "excelente", "fantástico",
            "maravilloso", "genial", "increíble", "estupendo", "bien", "perfecto",
            "animado", "entusiasmado", "satisfecho", "positivo", "optimista",
            "dichoso", "radiante", "eufórico", "encantado", "gozoso", "jubiloso",
            "regocijado", "complacido", "afortunado", "bendecido", "próspero",
            "exitoso", "logrado", "realizado", "emocionada",
        ],
        "weight": 1.0,
        "color": "#4CAF50",
        "emoji": "😊",
    },
    "tristeza": {
        "keywords": [
            "triste", "deprimido", "melancólico", "llorar", "llorando", "soledad",
            "solo", "vacío", "desesperado", "sin esperanza", "infeliz", "desanimado",
            "abatido", "angustiado", "apático", "pesimista", "desesperanzado",
            "desconsolado", "afligido", "apenado", "dolido", "lamentable",
            "desolado", "amargado", "inútil", "fracasado", "perdido", "oscuro",
            "llanto", "lágrimas", "pena", "sufrimiento", "hundido", "decaído",
            "nada tiene sentido", "sin ganas", "no vale la pena",
        ],
        "weight": 1.0,
        "color": "#2196F3",
        "emoji": "😢",
    },
    "ansiedad": {
        "keywords": [
            "ansioso", "ansiosa", "nervioso", "nerviosa", "preocupado", "preocupada",
            "angustia", "pánico", "miedo", "temor", "asustado", "asustada",
            "inquieto", "intranquilo", "agitado", "tenso", "estresado", "estresada",
            "agobiado", "sobrepasado", "abrumado", "insomnio", "no puedo dormir",
            "taquicardia", "fobia", "hiperventil", "pensamientos acelerados",
            "catastrofizar", "anticipar lo peor", "preocupación", "angustiado",
        ],
        "weight": 1.0,
        "color": "#FF9800",
        "emoji": "😰",
    },
    "enojo": {
        "keywords": [
            "enojado", "enojada", "furioso", "furiosa", "molesto", "molesta",
            "irritado", "frustrado", "frustrada", "rabioso", "rabia", "cólera",
            "indignado", "indignada", "resentido", "odio", "detesto", "histérico",
            "colérico", "iracundo", "exasperado", "hostil", "agresivo",
            "explosivo", "impulsivo", "no soporto", "me saca de quicio",
            "me desespera", "me harta", "injusto", "injusticia",
        ],
        "weight": 1.0,
        "color": "#F44336",
        "emoji": "😠",
    },
    "calma": {
        "keywords": [
            "tranquilo", "tranquila", "calmado", "calmada", "sereno", "serena",
            "en paz", "relajado", "relajada", "equilibrado", "estable", "centrado",
            "meditando", "mindfulness", "plácido", "apacible", "sosegado",
            "reposado", "pacífico", "despreocupado", "confiado", "confiada",
            "seguro", "segura", "aceptación", "gratitud", "presente", "fluir",
            "sin prisa", "disfrutando", "respirando",
        ],
        "weight": 1.0,
        "color": "#00BCD4",
        "emoji": "😌",
    },
    "agotamiento": {
        "keywords": [
            "cansado", "cansada", "agotado", "agotada", "exhausto", "exhausta",
            "sin energía", "burnout", "sobrecargado", "fatigado", "fatigada",
            "débil", "sin fuerzas", "drenado", "no tengo ganas", "todo me pesa",
            "desgastado", "sin motivación", "rendido", "rendida", "no puedo más",
            "al límite", "desbordado", "saturado", "saturada", "agotamiento",
        ],
        "weight": 1.0,
        "color": "#9E9E9E",
        "emoji": "😴",
    },
}

NEGATION_WORDS = {"no", "nunca", "jamás", "nada", "sin", "ni", "tampoco", "nadie"}
INTENSIFIERS   = {"muy", "mucho", "demasiado", "bastante", "increíblemente",
                  "extremadamente", "super", "realmente", "totalmente", "profundamente",
                  "completamente", "absolutamente"}

# Palabras negativas "comodín" que aumentan riesgo/negatividad general
GENERIC_NEGATIVE = {"mal", "malo", "mala", "terrible", "horrible", "fatal",
                     "pésimo", "pésima", "peor", "negativo", "negativa"}
GENERIC_POSITIVE = {"bien", "bueno", "buena", "excelente", "mejor", "genial",
                     "positivo", "positiva", "perfecto", "perfecta"}


class EmotionAnalyzer:
    """Analizador de emociones basado en léxico con ponderación contextual."""

    def __init__(self):
        self.history: list[dict] = []
        self.style_analyzer = StyleAnalyzer()
        # Construir índice invertido keyword -> emoción para búsqueda rápida
        self._kw_index: dict[str, list[str]] = {}
        for emotion, data in EMOTION_LEXICON.items():
            for kw in data["keywords"]:
                self._kw_index.setdefault(kw, []).append(emotion)

    # ── API pública ─────────────────────────────────────────────────────────────

    def analyze(self, text: str) -> dict:
        if not text or not text.strip():
            return self._empty_result()

        text_lower = self._normalize(text)
        tokens = text_lower.split()

        lexical_scores = self._score_emotions(text_lower, tokens)

        # ── Análisis de estilo de escritura (independiente de las palabras) ──
        style_result = self.style_analyzer.analyze(text)
        style_bias = self.style_analyzer.map_to_emotion_bias(style_result["style_signals"])

        emotion_scores = self._blend_lexical_and_style(lexical_scores, style_bias)

        primary, confidence = self._pick_primary(emotion_scores)
        risk = self._risk_level(emotion_scores)
        overall = self._overall_sentiment(emotion_scores)

        result = {
            "text": text,
            "primary_emotion": primary,
            "emotions_detected": emotion_scores,
            "lexical_emotions": lexical_scores,
            "style_analysis": style_result,
            "overall_score": round(overall, 3),
            "risk_level": risk,
            "confidence": round(confidence, 3),
            "timestamp": datetime.now().isoformat(),
            "recommendations": self._recommendations(primary, risk),
        }
        self.history.append(result)
        return result

    def _blend_lexical_and_style(self, lexical: dict[str, float],
                                  style_bias: dict[str, float]) -> dict[str, float]:
        """
        Combina el puntaje léxico (qué palabras se usan) con el sesgo de
        estilo (cómo está escrito el texto). El estilo pesa menos que el
        léxico (30%) porque su rol es matizar/reforzar, no decidir solo.
        Si el léxico no detectó nada (todo 0 o "vacío"), el estilo puede
        aportar una señal inicial aunque débil.
        """
        STYLE_WEIGHT = 0.3
        blended: dict[str, float] = {}
        for emotion in lexical:
            lex_val = lexical.get(emotion, 0.0)
            bias_val = style_bias.get(emotion, 0.0)
            combined = lex_val * (1 - STYLE_WEIGHT) + bias_val * STYLE_WEIGHT
            blended[emotion] = round(max(0.0, min(1.0, combined)), 3)
        return blended

    def batch_analyze(self, texts: list[str]) -> list[dict]:
        return [self.analyze(t) for t in texts]

    def trend_analysis(self, n_last: int = 7) -> dict:
        recent = self.history[-n_last:] if len(self.history) >= n_last else self.history
        if not recent:
            return {"trend": "sin_datos", "average_score": 0.0, "dominant_emotion": None}
        scores = [r["overall_score"] for r in recent]
        avg = sum(scores) / len(scores)
        trend = ("mejorando" if scores[-1] > scores[0] + 0.05
                 else "empeorando" if scores[-1] < scores[0] - 0.05 else "estable")
        emotions = [r["primary_emotion"] for r in recent]
        dominant = max(set(emotions), key=emotions.count)
        return {"trend": trend, "average_score": round(avg, 3),
                "dominant_emotion": dominant, "entries_analyzed": len(recent)}

    # ── Internos ────────────────────────────────────────────────────────────────

    def _normalize(self, text: str) -> str:
        """Lowercase + quitar puntuación excepto tildes."""
        text = text.lower()
        # Reemplazar signos de puntuación y símbolos por espacios
        text = re.sub(r"[^\w\sáéíóúüñ]", " ", text)
        # Colapsar espacios
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _score_emotions(self, text_lower: str, tokens: list[str]) -> dict[str, float]:
        """Cuenta coincidencias de keywords con contexto de negación e intensificación."""
        raw: dict[str, float] = {e: 0.0 for e in EMOTION_LEXICON}

        i = 0
        while i < len(tokens):
            token = tokens[i]

            # Detectar negación en ventana anterior (2 tokens)
            negated = any(tokens[max(0, i-k)] in NEGATION_WORDS for k in range(1, 3))
            # Detectar intensificador en ventana anterior (2 tokens)
            intensity = 1.5 if any(tokens[max(0, i-k)] in INTENSIFIERS for k in range(1, 3)) else 1.0

            # Coincidencia exacta por token
            matched_emotions = self._kw_index.get(token, [])

            # También probar bigramas y trigramas contra el texto completo
            if not matched_emotions:
                for kw, emotions in self._kw_index.items():
                    if " " in kw and kw in text_lower:
                        matched_emotions = emotions
                        break

            for emotion in matched_emotions:
                delta = 1.0 * intensity
                if negated:
                    # La negación de una emoción suma un poco a la opuesta
                    # e.g., "no estoy triste" -> resta tristeza, suma un poco calma
                    raw[emotion] -= delta * 0.5
                else:
                    raw[emotion] += delta

            i += 1

        # Palabras genéricas
        for token in tokens:
            if token in GENERIC_NEGATIVE:
                raw["tristeza"]    += 0.3
                raw["agotamiento"] += 0.2
            elif token in GENERIC_POSITIVE:
                raw["alegría"] += 0.3
                raw["calma"]   += 0.2

        # Convertir a [0, 1]: normalizar por máximo o usar sigmoid suave
        max_val = max(raw.values()) if any(v > 0 for v in raw.values()) else 1.0
        if max_val <= 0:
            return {e: 0.1 for e in raw}

        normalized: dict[str, float] = {}
        for e, v in raw.items():
            # Puntaje relativo, clamp 0-1
            normalized[e] = round(max(0.0, min(1.0, v / max_val)), 3)

        return normalized

    def _pick_primary(self, scores: dict) -> tuple[str, float]:
        if not scores:
            return "neutral", 0.5
        # Emoción con mayor score
        primary = max(scores, key=scores.get)
        # Confianza: qué tan separada está del segundo
        sorted_scores = sorted(scores.values(), reverse=True)
        top = sorted_scores[0]
        second = sorted_scores[1] if len(sorted_scores) > 1 else 0
        confidence = (top - second + 0.01) / (top + 0.01) if top > 0 else 0.5
        return primary, min(1.0, confidence)

    def _overall_sentiment(self, scores: dict) -> float:
        """Sentimiento global 0 (muy negativo) a 1 (muy positivo)."""
        pos_weight = scores.get("alegría", 0) * 1.0 + scores.get("calma", 0) * 0.8
        neg_weight = (scores.get("tristeza",    0) * 1.0
                    + scores.get("ansiedad",    0) * 0.9
                    + scores.get("enojo",       0) * 0.8
                    + scores.get("agotamiento", 0) * 0.6)
        raw = (pos_weight - neg_weight)  # rango aprox -3 a +2
        # Mapear a 0-1 con sigmoid suave
        return round(max(0.0, min(1.0, (raw + 1.5) / 3.0)), 3)

    def _risk_level(self, scores: dict) -> str:
        danger = scores.get("tristeza", 0) * 1.2 + scores.get("ansiedad", 0) * 1.0
        if danger > 1.4:
            return "alto"
        if danger > 0.8:
            return "medio"
        return "bajo"

    def _recommendations(self, emotion: str, risk: str) -> list[str]:
        base = {
            "alegría":    ["Aprovecha esta energía positiva para conectar con tus metas.",
                           "Comparte tu bienestar con quienes te rodean."],
            "tristeza":   ["Habla con alguien de confianza sobre cómo te sientes.",
                           "Considera escribir un diario emocional diario.",
                           "Un especialista puede acompañarte si el malestar persiste."],
            "ansiedad":   ["Practica respiración diafragmática: 4 seg inhalar, 4 retener, 4 exhalar.",
                           "Reduce cafeína y pantallas antes de dormir.",
                           "El ejercicio moderado reduce el cortisol."],
            "enojo":      ["Toma distancia física antes de responder impulsivamente.",
                           "Escribe lo que sientes antes de actuar.",
                           "Identifica el detonante subyacente, no solo la emoción."],
            "calma":      ["Mantén esta actitud con una rutina de meditación corta.",
                           "Documenta qué te genera esta calma para replicarlo."],
            "agotamiento":["Prioriza el sueño como pilar de salud mental.",
                           "Aprende a delegar y a decir 'no' cuando sea necesario.",
                           "Incluye micro-descansos de 5 min cada hora de trabajo."],
        }
        recs = list(base.get(emotion, ["Mantén un seguimiento diario de tus emociones."]))
        if risk == "alto":
            recs.append("⚠️ Tu nivel de riesgo emocional es alto. Consulta a un profesional.")
        return recs

    def _empty_result(self) -> dict:
        return {
            "text": "",
            "primary_emotion": "neutral",
            "emotions_detected": {e: 0.1 for e in EMOTION_LEXICON},
            "overall_score": 0.5,
            "risk_level": "bajo",
            "confidence": 0.0,
            "timestamp": datetime.now().isoformat(),
            "recommendations": ["Escribe cómo te sientes para comenzar el análisis."],
        }
