try:
    import wmi
except ImportError:
    wmi = None

try:
    from text_to_speech import speak
except Exception:
    def speak(text):
        print(text)

def set_brightness_windows(percentage):
    if wmi is None:
        raise RuntimeError("WMI library not installed. Please run: pip install wmi")
    
    try:
        w = wmi.WMI(namespace='wmi')
        brightness_methods = w.WmiMonitorBrightnessMethods()[0]
        brightness_methods.WmiSetBrightness(int(percentage), 0)
        speak(f"Brightness set to {percentage}%")
    except IndexError:
        speak("No monitor with brightness control found on this system")
    except Exception as e:
        speak(f"Error setting brightness: {e}")