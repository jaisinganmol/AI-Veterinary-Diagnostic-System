# voice/listener.py
import speech_recognition as sr
from typing import Optional
import config


class SpeechToText:
    """Convert speech to text using Google (free)"""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        print("Calibrating microphone...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Microphone ready (using Google Speech Recognition)")

    def listen(self, timeout: int = config.LISTEN_TIMEOUT) -> Optional[str]:
        """Listen for speech and convert to text"""
        print("\nListening... (speak now)")

        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=config.PHRASE_TIME_LIMIT
                )

            print("Converting speech to text...")

            # Use Google (free, no API key needed)
            text = self.recognizer.recognize_google(audio)

            print(f"Heard: '{text}'")
            return text

        except sr.WaitTimeoutError:
            print("No speech detected")
            return None
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None