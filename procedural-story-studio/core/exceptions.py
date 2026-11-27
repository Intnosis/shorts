"""Application errors. Each message should tell the user what to do next."""


class StudioError(Exception):
    """Base class for all expected application errors."""


class PromptError(StudioError):
    """The prompt cannot be used."""


class DependencyError(StudioError):
    """A required external tool or voice model is missing."""


class RenderError(StudioError):
    """Blender failed or produced incomplete output."""


class AudioError(StudioError):
    """Speech generation or audio mixing failed."""


class EncodingError(StudioError):
    """FFmpeg or FFprobe failed."""


class CancelledError(StudioError):
    """The user cancelled the task."""
