import os
import threading
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY")
AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION")

def transcribe_audio(audio_path: str, timeout_minutes: int = 15) -> str:
    # Azure speech config
    speech_config = speechsdk.SpeechConfig(subscription=AZURE_SPEECH_KEY, region=AZURE_SPEECH_REGION)
    audio_config = speechsdk.AudioConfig(filename=audio_path)
    speech_config.output_format = speechsdk.OutputFormat.Detailed

    # First, do a one-time quick recognition
    recognizer_once = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
    print("Running recognize_once...")
    result_once = recognizer_once.recognize_once()
    
    results = []
    if result_once.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"[Once] Recognized: {result_once.text}")
        results.append("[Once] " + result_once.text)
    elif result_once.reason == speechsdk.ResultReason.NoMatch:
        print("[Once] No speech recognized.")
    elif result_once.reason == speechsdk.ResultReason.Canceled:
        cancellation = speechsdk.CancellationDetails.from_result(result_once)
        print(f"[Once] Canceled: {cancellation.reason}, {cancellation.error_details}")

    # Now, do continuous recognition
    recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
    stop_event = threading.Event()

    def recognized_handler(evt):
        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print(f"[Continuous] Recognized: {evt.result.text}")
            results.append(evt.result.text)

    def session_stopped_handler(evt):
        print("Session stopped.")
        stop_event.set()

    recognizer.recognized.connect(recognized_handler)
    recognizer.session_stopped.connect(session_stopped_handler)

    print("Starting continuous recognition...")
    recognizer.start_continuous_recognition()

    stop_event.wait(timeout=timeout_minutes * 60)

    recognizer.stop_continuous_recognition()
    print("Recognition finished.")

    return "\n".join(results)
