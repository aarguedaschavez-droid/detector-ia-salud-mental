"""
Módulo de recomendaciones personalizadas.
Objetivo: Reducir los niveles de estrés de los usuarios en un 20% con recomendaciones adaptadas.
"""

from datetime import datetime


# ── Base de conocimiento de intervenciones ──────────────────────────────────────
INTERVENTIONS = {
    "respiración": {
        "title": "Respiración 4-7-8",
        "description": "Técnica de respiración para reducir ansiedad en minutos.",
        "steps": [
            "Siéntate cómodo con la espalda recta.",
            "Exhala completamente por la boca.",
            "Cierra la boca e inhala por la nariz contando hasta 4.",
            "Retén el aire contando hasta 7.",
            "Exhala completamente por la boca contando hasta 8.",
            "Repite el ciclo 3-4 veces.",
        ],
        "duration_min": 5,
        "targets": ["ansiedad", "enojo", "agotamiento"],
        "stress_reduction": 0.25,
    },
    "mindfulness": {
        "title": "Escaneo corporal de 5 minutos",
        "description": "Técnica de mindfulness para reconectar con el presente.",
        "steps": [
            "Siéntate o acuéstate en una posición cómoda.",
            "Cierra los ojos y respira profundo 3 veces.",
            "Dirige tu atención a los pies: ¿qué sensaciones hay?",
            "Sube lentamente por piernas, abdomen, pecho, hombros, cuello y cabeza.",
            "Observa sin juzgar. Si tu mente divaga, regresa al cuerpo.",
            "Termina con 3 respiraciones profundas.",
        ],
        "duration_min": 5,
        "targets": ["ansiedad", "agotamiento", "enojo"],
        "stress_reduction": 0.20,
    },
    "diario_gratitud": {
        "title": "Diario de gratitud",
        "description": "Escribe 3 cosas positivas del día para reprogramar el sesgo negativo.",
        "steps": [
            "Toma papel o abre una nota digital.",
            "Escribe 3 cosas por las que hoy estás agradecido (pequeñas o grandes).",
            "Para cada una, escribe por qué te importa.",
            "Hazlo idealmente antes de dormir.",
        ],
        "duration_min": 10,
        "targets": ["tristeza", "agotamiento"],
        "stress_reduction": 0.15,
    },
    "ejercicio": {
        "title": "Activación física de 10 minutos",
        "description": "El movimiento libera endorfinas que mejoran el estado de ánimo.",
        "steps": [
            "Haz 20 saltos de tijera.",
            "Haz 10 sentadillas lentas.",
            "Camina en el lugar levantando las rodillas por 2 minutos.",
            "Estira brazos, cuello y espalda por 2 minutos.",
        ],
        "duration_min": 10,
        "targets": ["tristeza", "ansiedad", "agotamiento", "enojo"],
        "stress_reduction": 0.22,
    },
    "conexion_social": {
        "title": "Conexión social positiva",
        "description": "Las relaciones interpersonales son el factor protector #1 de salud mental.",
        "steps": [
            "Identifica a una persona de confianza en tu vida.",
            "Contáctala hoy: mensaje, llamada o en persona.",
            "Comparte algo de cómo te sientes (no tienes que entrar en detalle).",
            "Escucha también cómo está ella.",
        ],
        "duration_min": 15,
        "targets": ["tristeza", "ansiedad"],
        "stress_reduction": 0.18,
    },
    "restructuracion_cognitiva": {
        "title": "Reestructuración cognitiva",
        "description": "Identifica y cuestiona pensamientos negativos automáticos.",
        "steps": [
            "Escribe el pensamiento negativo que tienes.",
            "Pregúntate: ¿qué evidencia tengo a favor y en contra?",
            "Pregúntate: ¿qué le diría a un amigo en esta situación?",
            "Escribe una versión más equilibrada del pensamiento.",
        ],
        "duration_min": 15,
        "targets": ["ansiedad", "tristeza", "enojo"],
        "stress_reduction": 0.20,
    },
    "higiene_sueño": {
        "title": "Rutina de higiene de sueño",
        "description": "El sueño de calidad es la base del equilibrio emocional.",
        "steps": [
            "Define una hora fija para acostarte y respétala.",
            "Apaga pantallas 1 hora antes de dormir.",
            "Mantén tu habitación fresca (18-20°C) y oscura.",
            "Evita cafeína después de las 2 pm.",
            "Si no puedes dormir en 20 min, levántate y haz algo tranquilo.",
        ],
        "duration_min": 0,
        "targets": ["agotamiento", "ansiedad"],
        "stress_reduction": 0.28,
    },
}

PROFESSIONAL_RESOURCES = [
    {"name": "Línea de Salud Mental Perú", "contact": "113 (opción 5)", "available": "24/7"},
    {"name": "MINSA - Centro de Salud Mental", "contact": "www.minsa.gob.pe", "available": "Lunes a Viernes"},
    {"name": "INSM Honorio Delgado", "contact": "(01) 631-8900", "available": "Lunes a Viernes 8am-6pm"},
]


class RecommendationEngine:
    """Motor de recomendaciones personalizadas basado en el estado emocional del usuario."""

    def __init__(self):
        self.session_history: list[dict] = []

    def get_recommendations(self, emotion: str, risk_level: str,
                             history_emotions: list[str] = None) -> dict:
        """
        Genera recomendaciones personalizadas.

        Args:
            emotion: emoción primaria detectada
            risk_level: 'bajo', 'medio', 'alto'
            history_emotions: lista de emociones recientes para personalización

        Returns:
            dict con intervenciones, mensaje personalizado y recursos.
        """
        # Filtrar intervenciones relevantes para la emoción
        relevant = [
            (key, data)
            for key, data in INTERVENTIONS.items()
            if emotion in data["targets"]
        ]

        # Ordenar por reducción de estrés estimada
        relevant.sort(key=lambda x: x[1]["stress_reduction"], reverse=True)

        # Seleccionar top 3
        top_interventions = [data for _, data in relevant[:3]]

        # Si no hay específicas, dar generales
        if not top_interventions:
            top_interventions = [INTERVENTIONS["respiración"],
                                 INTERVENTIONS["diario_gratitud"]]

        # Mensaje personalizado
        message = self._build_message(emotion, risk_level, history_emotions)

        # Calcular reducción de estrés estimada
        avg_reduction = (
            sum(i["stress_reduction"] for i in top_interventions) / len(top_interventions)
        )

        result = {
            "message": message,
            "interventions": top_interventions,
            "estimated_stress_reduction": f"{avg_reduction * 100:.0f}%",
            "risk_level": risk_level,
            "professional_resources": PROFESSIONAL_RESOURCES if risk_level == "alto" else [],
            "timestamp": datetime.now().isoformat(),
        }
        self.session_history.append(result)
        return result

    def quick_tip(self, emotion: str) -> str:
        """Consejo rápido de una línea."""
        tips = {
            "alegría": "✨ ¡Excelente momento! Escribe qué generó esta alegría para recordarlo.",
            "tristeza": "💙 La tristeza es válida. Permite sentirla sin juzgarte.",
            "ansiedad": "🌬️ Respira: 4 seg inhalar, 4 retener, 4 exhalar. Repite 3 veces.",
            "enojo": "🌡️ Antes de reaccionar, espera 10 segundos. El cerebro necesita ese tiempo.",
            "calma": "🌿 Aprovecha esta calma para planificar algo importante.",
            "agotamiento": "⚡ Un descanso de 20 min ahora es más productivo que seguir forzado.",
        }
        return tips.get(emotion, "🧠 Sigue monitoreando tus emociones. Cada registro importa.")

    def _build_message(self, emotion: str, risk: str, history: list[str] = None) -> str:
        emotion_labels = {
            "alegría": "alegría",
            "tristeza": "tristeza",
            "ansiedad": "ansiedad",
            "enojo": "enojo o frustración",
            "calma": "calma",
            "agotamiento": "agotamiento",
        }
        label = emotion_labels.get(emotion, emotion)

        if risk == "alto":
            base = (
                f"Detectamos indicadores elevados de {label}. "
                "Es importante que no enfrentes esto solo/a. "
                "Las siguientes técnicas pueden ayudarte de inmediato, "
                "pero considera hablar con un profesional."
            )
        elif risk == "medio":
            base = (
                f"Tu estado emocional muestra {label} en un nivel moderado. "
                "Con práctica regular, las siguientes técnicas pueden reducir "
                "tu estrés en un 20% o más."
            )
        else:
            base = (
                f"Tu bienestar emocional muestra {label}. "
                "Aquí tienes herramientas para mantener o mejorar tu equilibrio."
            )

        # Personalizar si hay historial
        if history and len(history) >= 3:
            recent_negative = sum(1 for e in history[-3:] if e in ("tristeza", "ansiedad", "enojo"))
            if recent_negative >= 2:
                base += (
                    " Hemos notado que has experimentado emociones difíciles "
                    "en los últimos días. La constancia en estas técnicas es clave."
                )

        return base
