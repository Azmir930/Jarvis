import wmi
try:
    from text_to_speech import speak
except Exception:
    def speak(text):
        print(text)

def set_brightness_windows(percentage):
    try:
        w = wmi.WMI(namespace='wmi')
        brightness_methods = w.WmiMonitorBrightnessMethods()[0]
        brightness_methods.WmiSetBrightness(int(percentage), 0)
        speak(f"Brightness set to {percentage}%")
    except Exception as e:
        speak(f"Error: {e}")