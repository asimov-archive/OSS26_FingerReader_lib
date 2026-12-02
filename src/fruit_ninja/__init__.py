"""Finger Slash: webcam fingertip fruit-slicing game helpers."""

from .core import detect_slice, save_high_score, track_fingertip
from .stream import WebcamStream

__all__ = ["WebcamStream", "detect_slice", "save_high_score", "track_fingertip"]
