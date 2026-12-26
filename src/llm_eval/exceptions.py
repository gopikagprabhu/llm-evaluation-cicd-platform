"""Project-specific exceptions.

A shared base class lets callers catch every expected platform error at once,
while unexpected bugs still surface with a full traceback.
"""


class LLMEvalError(Exception):
    """Base class for all expected platform errors."""


class ConfigurationError(LLMEvalError):
    """Raised when settings are missing or invalid."""


class ProviderError(LLMEvalError):
    """Raised when a language model provider cannot return an answer."""


class DatasetError(LLMEvalError):
    """Raised when a dataset cannot be loaded or validated."""


class ResultStorageError(LLMEvalError):
    """Raised when evaluation results cannot be saved."""