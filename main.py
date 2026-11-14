"""Jarvis voice assistant. Start with:  python main.py"""
from jarvis.assistant import run

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\nStopped.")
