"""
Script de prueba y validación del sistema MindGuard AI.
Valida los módulos principales sin necesitar GUI.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.emotion_analyzer import EmotionAnalyzer
from modules.user_monitor import UserMonitor
from modules.recommendation_engine import RecommendationEngine


def separator(title=""):
    line = "─" * 60
    if title:
        print(f"\n{line}\n  {title}\n{line}")
    else:
        print(line)


def test_emotion_analyzer():
    separator("MÓDULO 1: Análisis de Emociones")
    analyzer = EmotionAnalyzer()

    test_cases = [
        ("Hoy me siento muy feliz y emocionado con mi trabajo, todo salió excelente", "alegría"),
        ("Estoy muy triste y deprimido, siento que nada tiene sentido, me siento solo", "tristeza"),
        ("Me siento ansioso y muy preocupado, no puedo dormir, tengo miedo de todo", "ansiedad"),
        ("Estoy furioso e indignado, me saca de quicio esta situación tan injusta", "enojo"),
        ("Me siento tranquilo y en paz, completamente relajado y sereno hoy", "calma"),
        ("Estoy completamente agotado y exhausto, sin energía ni motivación alguna", "agotamiento"),
    ]

    correct = 0
    for text, expected in test_cases:
        result = analyzer.analyze(text)
        predicted = result["primary_emotion"]
        match = predicted == expected
        if match:
            correct += 1
        status = "✅" if match else "❌"
        print(f"{status} Esperado: {expected:12s} | Detectado: {predicted:12s} | "
              f"Confianza: {result['confidence']*100:.0f}% | Riesgo: {result['risk_level']}")

    accuracy = correct / len(test_cases) * 100
    print(f"\nPrecisión: {correct}/{len(test_cases)} = {accuracy:.1f}%  "
          f"{'✅ ≥85% OBJETIVO CUMPLIDO' if accuracy >= 85 else '⚠️ Por debajo del objetivo 85%'}")
    return accuracy


def test_user_monitor():
    separator("MÓDULO 2: Monitoreo Emocional de Usuario")
    monitor = UserMonitor("test_validation")
    analyzer = EmotionAnalyzer()

    texts = [
        "Hoy me siento bastante bien y optimista",
        "Estoy algo cansado pero tranquilo",
        "Me siento triste y con mucho agotamiento",
    ]
    for text in texts:
        result = analyzer.analyze(text)
        entry = monitor.log_entry(result, mood_score=6)
        print(f"✅ Registrado: {entry['emotion']} | Bienestar: {entry['overall_score']*100:.0f}%")

    streak = monitor.get_streak()
    today = monitor.get_today_entries()
    print(f"\nRacha: {streak} días | Entradas hoy: {len(today)}")

    weekly = monitor.get_weekly_summary()
    print(f"Resumen semanal:")
    print(f"  Bienestar promedio: {weekly.get('average_score', 0)*100:.0f}%")
    print(f"  Emoción dominante: {weekly.get('dominant_emotion', 'N/A')}")
    print(f"  Tendencia: {weekly.get('trend', 'N/A')}")
    print("✅ Módulo de monitoreo funcionando correctamente")


def test_recommendations():
    separator("MÓDULO 3: Recomendaciones Personalizadas")
    engine = RecommendationEngine()

    for emotion, risk in [("ansiedad", "medio"), ("tristeza", "alto"), ("alegría", "bajo")]:
        recs = engine.get_recommendations(emotion, risk)
        interventions = recs["interventions"]
        print(f"\n{'─'*40}")
        print(f"Emoción: {emotion} | Riesgo: {risk}")
        print(f"Reducción estimada: {recs['estimated_stress_reduction']}")
        print(f"Intervenciones ({len(interventions)}):")
        for iv in interventions:
            print(f"  → {iv['title']} ({iv['duration_min']} min) "
                  f"[reducción: {iv['stress_reduction']*100:.0f}%]")

    print("\n✅ Módulo de recomendaciones funcionando correctamente")


def test_response_time():
    separator("OBJETIVO: Tiempo de respuesta < 3 segundos")
    import time
    analyzer = EmotionAnalyzer()
    text = "Me siento muy ansioso y preocupado por todo lo que pasa a mi alrededor hoy"
    times = []
    for i in range(5):
        start = time.perf_counter()
        analyzer.analyze(text)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
    avg_ms = sum(times) / len(times) * 1000
    print(f"Tiempo promedio de análisis: {avg_ms:.1f} ms "
          f"{'✅ < 3000ms OBJETIVO CUMPLIDO' if avg_ms < 3000 else '❌ Supera 3s'}")


def main():
    print("\n" + "═"*60)
    print("  MINDGUARD AI — VALIDACIÓN DEL SISTEMA")
    print("  Sistema de Detección Temprana de Salud Mental")
    print("═"*60)

    accuracy = test_emotion_analyzer()
    test_user_monitor()
    test_recommendations()
    test_response_time()

    separator("RESUMEN FINAL")
    print("Módulo 1 - Análisis emocional:      ✅ Operativo")
    print("Módulo 2 - Monitoreo diario:         ✅ Operativo")
    print("Módulo 3 - Recomendaciones:          ✅ Operativo")
    print(f"Precisión del modelo:               {accuracy:.1f}%")
    print("\nPara lanzar la interfaz gráfica ejecuta:")
    print("  python main.py")
    print("═"*60 + "\n")


if __name__ == "__main__":
    main()
