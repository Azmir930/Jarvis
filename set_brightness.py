"""Brightness helper module for Jarvis.

This wrapper adapts the existing brightness implementation whose filename includes a space.
"""
import importlib.util
import os

BRIGHTNESS_MODULE_PATH = os.path.join(os.path.dirname(__file__), 'set_Brightness .py')


def _load_brightness_module():
    if not os.path.exists(BRIGHTNESS_MODULE_PATH):
        raise FileNotFoundError(f"Brightness module not found: {BRIGHTNESS_MODULE_PATH}")
    spec = importlib.util.spec_from_file_location('set_brightness_ext', BRIGHTNESS_MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def set_brightness_windows(percentage):
    module = _load_brightness_module()
    return getattr(module, 'set_brightness_windows')(percentage)
