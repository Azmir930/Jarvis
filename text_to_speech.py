import platform
import subprocess
import threading

try:
    import comtypes.client as comtypes_client
except Exception:
    comtypes_client = None

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

_sapi_voice = None
_pyttsx3_engine = None
_engine_lock = threading.Lock()
_sapi_lock = threading.Lock()
_sapi_thread = None
_fallback_process = None


def _initialize_sapi_voice():
    global _sapi_voice
    if _sapi_voice is not None:
        return _sapi_voice
    if platform.system() != 'Windows' or comtypes_client is None:
        return None
    try:
        voice = comtypes_client.CreateObject('SAPI.SpVoice')
        voice.Volume = 100
        voice.Rate = 0
        _sapi_voice = voice
        return _sapi_voice
    except Exception:
        return None


def _initialize_pyttsx3():
    global _pyttsx3_engine
    if _pyttsx3_engine is not None:
        return _pyttsx3_engine
    if pyttsx3 is None:
        return None
    try:
        engine = pyttsx3.init(driverName='sapi5' if platform.system() == 'Windows' else None)
        engine.setProperty('rate', 170)
        engine.setProperty('volume', 1.0)
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
        _pyttsx3_engine = engine
        return engine
    except Exception:
        return None


def _stop_current_speech():
    global _fallback_process, _sapi_thread
    try:
        voice = _initialize_sapi_voice()
        if voice is not None:
            voice.Speak('', 2)
    except Exception:
        pass

    try:
        engine = _initialize_pyttsx3()
        if engine is not None:
            engine.stop()
    except Exception:
        pass

    if _fallback_process is not None:
        try:
            if _fallback_process.poll() is None:
                _fallback_process.terminate()
        except Exception:
            pass
        _fallback_process = None

    if _sapi_thread is not None:
        try:
            if _sapi_thread.is_alive():
                _sapi_thread.join(timeout=0.5)
        except Exception:
            pass
        _sapi_thread = None


def _speak_windows_fallback(text: str) -> bool:
    global _fallback_process
    if platform.system() != 'Windows':
        return False
    _stop_current_speech()
    try:
        command = (
            'Add-Type -AssemblyName System.Speech; '
            '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
            '$s.Rate = 0; $s.Volume = 100; '
            '$input = [Console]::In.ReadToEnd(); '
            '$s.Speak($input);'
        )
        _fallback_process = subprocess.Popen(
            ['powershell', '-NoProfile', '-Command', command],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        if _fallback_process.stdin is not None:
            _fallback_process.stdin.write(text)
            _fallback_process.stdin.close()
            return True
    except Exception:
        _fallback_process = None
    return False


def _speak_sapi(text: str) -> bool:
    global _sapi_thread
    voice = _initialize_sapi_voice()
    if voice is None:
        return False
    with _sapi_lock:
        _stop_current_speech()

        def _run_speech():
            global _sapi_thread
            try:
                voice.Speak(text, 3)
            except Exception:
                pass
            finally:
                _sapi_thread = None

        thread = threading.Thread(target=_run_speech, daemon=True)
        _sapi_thread = thread
        thread.start()
    return True

def _speak_pyttsx3(text: str) -> bool:
    engine = _initialize_pyttsx3()
    if engine is None:
        return False
    with _engine_lock:
        _stop_current_speech()

        def _run_speech():
            try:
                engine.say(text)
                engine.runAndWait()
            except Exception:
                pass

        thread = threading.Thread(target=_run_speech, daemon=True)
        thread.start()
    return True


def speak(text: str) -> None:
    """Speak text with the best available TTS engine."""
    if _speak_sapi(text):
        return
    if _speak_pyttsx3(text):
        return
    _speak_windows_fallback(text)
