"""Finger Slash: webcam fingertip fruit-slicing game helpers."""

from .core import detect_slice, save_high_score, track_fingertip
from .hand_detector import HandDetector

__all__ = ["HandDetector", "detect_slice", "save_high_score", "track_fingertip"]
