# voice/speaker.py
import pyttsx3
import config


class TextToSpeech:
    """Convert text to speech"""

    def __init__(
            self,
            rate: int = config.SPEECH_RATE,
            volume: float = config.SPEECH_VOLUME
    ):
        print("Initializing text-to-speech...")
        self.engine = pyttsx3.init()

        # Set properties
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)

        # Optional: Change voice
        # voices = self.engine.getProperty('voices')
        # self.engine.setProperty('voice', voices[1].id)  # 0=male, 1=female

        print("Text-to-speech ready")

    def speak(self, text: str):
        """Speak the text"""
        if not text or not text.strip():
            return

        print(f"Speaking...")
        self.engine.say(text)
        self.engine.runAndWait()