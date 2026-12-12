"""Finger Reader: real-time hand landmark detection for webcam frames and images."""

from .hand_detector import HandDetector
from .stream import WebcamStream

__all__ = ["HandDetector", "WebcamStream"]
