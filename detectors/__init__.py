"""Detection-capability validators for authorized test environments."""

from .clipboard_detector import ClipboardAccessValidator
from .clipboard_monitor import ClipboardMonitor
from .config_detector import ConfigResearch
from .filesystem_detector import FilesystemArtifactValidator
from .input_detector import InputPatternValidator
from .network_detector import NetworkPatternValidator
from .network_monitor import NetworkMonitor
from .process_detector import ProcessVisibilityValidator
from .process_monitor import ProcessSignature, ProcessSignatureMonitor
from .screen_capture_detector import ScreenCaptureDetector
from .screen_detector import ScreenContentProtectionValidator
from .window_detector import WindowUIElementValidator
from ._support import DetectionChecker, detection_summary, TelemetryCorrelationChecker

__all__ = [
    "ClipboardAccessValidator", "ClipboardMonitor", "ConfigResearch", "FilesystemArtifactValidator",
    "InputPatternValidator", "NetworkPatternValidator", "NetworkMonitor",
    "ProcessVisibilityValidator", "ProcessSignature", "ProcessSignatureMonitor",
    "ScreenCaptureDetector", "ScreenContentProtectionValidator", "WindowUIElementValidator",
    "DetectionChecker", "detection_summary", "TelemetryCorrelationChecker",
]
