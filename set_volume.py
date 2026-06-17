try:
    from pycaw.pycaw_helper import AudioUtilities
except ImportError:
    try:
        from pycaw.pycaw import AudioUtilities
    except ImportError:
        AudioUtilities = None

try:
    from text_to_speech import speak
except Exception:
    def speak(text):
        print(text)


def _get_endpoint_volume():
    if AudioUtilities is None:
        raise RuntimeError("pycaw library not properly installed. Please run: pip install pycaw comtypes")
    device = AudioUtilities.GetSpeakers()
    return device.EndpointVolume


def get_volume_windows():
    volume = _get_endpoint_volume()
    current_volume = volume.GetMasterVolumeLevelScalar() * 100
    speak(f"The device is running on {int(round(current_volume, 2))}% volume level")


def set_volume_windows(percentage):
    volume = _get_endpoint_volume()
    volume.SetMasterVolumeLevelScalar(max(0.0, min(1.0, percentage / 100.0)), None)
    speak(f"Volume set to {percentage}%")
