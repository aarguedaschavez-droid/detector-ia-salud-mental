"""
Módulo de análisis de ESTILO de escritura.
A diferencia de emotion_analyzer.py (que mira QUÉ palabras se usan),
este módulo mira CÓMO está escrito el texto: mayúsculas, signos repetidos,
puntuación, longitud/fragmentación de frases y desorganización ortográfica.

La idea es que dos textos con las mismas palabras puedan dar señales
distintas según la forma en que fueron escritos. Por ejemplo:
  "no puedo más"          -> calmado en la forma
  "NO PUEDO MAAAS!!!!??"  -> forma muy alterada, aunque el léxico sea similar

Este análisis NO reemplaza al léxico, lo complementa.
"""

import re
from datetime import datetime


class StyleAnalyzer:
    """Analiza patrones formales de escritura como señal emocional complementaria."""

    def analyze(self, text: str) -> dict:
        if not text or not text.strip():
            return self._empty_result()

        raw = text.strip()
        sentences = self._split_sentences(raw)
        words = raw.split()

        metrics = {
            "caps_ratio":            self._caps_ratio(raw),
            "exclamation_repeats":   self._count_repeated(raw, "!"),
            "question_repeats":      self._count_repeated(raw, "?"),
            "ellipsis_count":        self._count_ellipsis(raw),
            "avg_sentence_len":      self._avg_sentence_length(sentences),
            "fragment_ratio":        self._fragment_ratio(sentences),
            "char_repetition_count": self._count_char_repetition(raw),
            "disorganization_score": self._disorganization_score(raw, words),
            "run_on_score":          self._run_on_score(raw, sentences),
        }

        style_scores = self._score_styles(metrics)
        primary_style, intensity = self._pick_primary(style_scores)

        result = {
            "text": text,
            "metrics": metrics,
            "style_signals": style_scores,
            "primary_style_signal": primary_style,
            "intensity": round(intensity, 3),
            "timestamp": datetime.now().isoformat(),
        }
        return result

    # ── Helpers de extracción de métricas ──────────────────────────────────────

    def _split_sentences(self, text: str) -> list[str]:
        # Divide por puntuación de cierre de frase, incluyendo cortes abruptos
        parts = re.split(r"[.!?¡¿]+", text)
        return [p.strip() for p in parts if p.strip()]

    def _caps_ratio(self, text: str) -> float:
        letters = [c for c in text if c.isalpha()]
        if not letters:
            return 0.0
        caps = sum(1 for c in letters if c.isupper())
        return round(caps / len(letters), 3)

    def _count_repeated(self, text: str, char: str) -> int:
        """Cuenta secuencias de 2+ repeticiones del signo (!! o ??)."""
        return len(re.findall(re.escape(char) + r"{2,}", text))

    def _count_ellipsis(self, text: str) -> int:
        return len(re.findall(r"\.{3,}|…", text))

    def _avg_sentence_length(self, sentences: list[str]) -> float:
        if not sentences:
            return 0.0
        lengths = [len(s.split()) for s in sentences]
        return round(sum(lengths) / len(lengths), 2)

    def _fragment_ratio(self, sentences: list[str]) -> float:
        """Proporción de frases muy cortas (<=3 palabras), indicador de
        pensamiento entrecortado o fragmentado."""
        if not sentences:
            return 0.0
        short = sum(1 for s in sentences if len(s.split()) <= 3)
        return round(short / len(sentences), 3)

    def _count_char_repetition(self, text: str) -> int:
        """Cuenta letras alargadas, ej. 'nooooo', 'porfaaa'."""
        return len(re.findall(r"([a-záéíóúñ])\1{2,}", text.lower()))

    def _disorganization_score(self, text: str, words: list[str]) -> float:
        """Heurística simple de desorganización ortográfica/tipográfica:
        palabras sin espacios tras puntuación, mezcla irregular de
        mayúsculas dentro de una palabra, y errores de tildes comunes
        no se evalúan (no hay corrector), pero sí patrones típicos de
        escritura apresurada o alterada."""
        if not words:
            return 0.0

        score = 0.0
        total = len(words)

        # Palabras con mezcla irregular de mayúsculas (ej: "nO", "PueDo")
        irregular_case = sum(
            1 for w in words
            if len(w) > 2 and not w.isupper() and not w.islower()
            and not w.istitle()
        )
        score += (irregular_case / total) * 0.6

        # Puntuación pegada a palabras sin espacio (ej: "bien,gracias")
        glued = len(re.findall(r"[a-záéíóúñ][,;:][a-záéíóúñ]", text.lower()))
        score += min(glued / max(total, 1), 0.3)

        # Múltiples espacios o saltos erráticos
        erratic_spacing = len(re.findall(r"\s{2,}", text))
        score += min(erratic_spacing * 0.05, 0.2)

        return round(min(score, 1.0), 3)

    def _run_on_score(self, text: str, sentences: list[str]) -> float:
        """Detecta frases muy largas sin pausas, típico de pensamiento
        acelerado (ansiedad) cuando hay pocas frases pero muchas palabras."""
        if not sentences:
            return 0.0
        long_sentences = [s for s in sentences if len(s.split()) >= 25]
        if not long_sentences:
            return 0.0
        commas_per_long = []
        for s in long_sentences:
            commas = s.count(",")
            commas_per_long.append(commas / max(len(s.split()), 1))
        avg_comma_density = sum(commas_per_long) / len(commas_per_long)
        # Pocas comas en frase larga = más "run-on" / acelerado
        run_on = (len(long_sentences) / len(sentences)) * (1 - min(avg_comma_density * 10, 1))
        return round(min(run_on, 1.0), 3)

    # ── Scoring de señales de estilo ────────────────────────────────────────────

    def _score_styles(self, m: dict) -> dict[str, float]:
        """
        Traduce métricas formales a señales de estilo (no emociones todavía):
          - intensidad_alta:   mayúsculas y signos repetidos -> exaltación/enojo
          - fragmentacion:     frases cortadas, puntos suspensivos -> tristeza/bloqueo
          - aceleracion:       frases largas sin pausa, pocas comas -> ansiedad
          - desorganizacion:   tipografía errática -> alteración general / posible crisis
        """
        intensidad_alta = (
            min(m["caps_ratio"] * 2.2, 1.0) * 0.45
            + min(m["exclamation_repeats"] / 3, 1.0) * 0.30
            + min(m["char_repetition_count"] / 3, 1.0) * 0.25
        )

        fragmentacion = (
            m["fragment_ratio"] * 0.55
            + min(m["ellipsis_count"] / 3, 1.0) * 0.45
        )

        aceleracion = (
            m["run_on_score"] * 0.6
            + min(max(m["avg_sentence_len"] - 20, 0) / 20, 1.0) * 0.4
        )

        desorganizacion = (
            m["disorganization_score"] * 0.7
            + min(m["question_repeats"] / 3, 1.0) * 0.3
        )

        scores = {
            "intensidad_alta": round(min(intensidad_alta, 1.0), 3),
            "fragmentacion":   round(min(fragmentacion, 1.0), 3),
            "aceleracion":     round(min(aceleracion, 1.0), 3),
            "desorganizacion": round(min(desorganizacion, 1.0), 3),
        }
        return scores

    def _pick_primary(self, scores: dict) -> tuple[str, float]:
        if not scores or all(v == 0 for v in scores.values()):
            return "neutral", 0.0
        primary = max(scores, key=scores.get)
        return primary, scores[primary]

    def map_to_emotion_bias(self, style_scores: dict) -> dict[str, float]:
        """
        Convierte señales de estilo en un sesgo (0-1 por emoción) que puede
        sumarse al análisis léxico de emotion_analyzer. No decide la emoción
        por sí solo: ajusta la confianza de lo que el léxico ya detectó.
        """
        return {
            "enojo":       round(style_scores.get("intensidad_alta", 0) * 0.8, 3),
            "ansiedad":    round(style_scores.get("aceleracion", 0) * 0.8
                               + style_scores.get("desorganizacion", 0) * 0.4, 3),
            "tristeza":    round(style_scores.get("fragmentacion", 0) * 0.7, 3),
            "agotamiento": round(style_scores.get("fragmentacion", 0) * 0.3, 3),
        }

    def _empty_result(self) -> dict:
        return {
            "text": "",
            "metrics": {},
            "style_signals": {"intensidad_alta": 0.0, "fragmentacion": 0.0,
                               "aceleracion": 0.0, "desorganizacion": 0.0},
            "primary_style_signal": "neutral",
            "intensity": 0.0,
            "timestamp": datetime.now().isoformat(),
        }
