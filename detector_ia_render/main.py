"""
DetectorIA — Punto de entrada principal.
Ejecutar: python main.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    from ui.server import run
    run()

if __name__ == "__main__":
    main()
