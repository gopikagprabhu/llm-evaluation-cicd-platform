"""Project-specific exceptions.

A shared base class lets callers catch every expected platform error at once,
while unexpected bugs still surface with a full traceback.
"""


class LLMEvalError(Exception):
    """Base class for all expected platform errors."""


class ConfigurationError(LLMEvalError):
    """Raised when settings are missing or invalid."""
