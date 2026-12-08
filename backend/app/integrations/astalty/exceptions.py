class AstaltyError(Exception):
    """Base exception for Astalty integration."""


class AstaltyNotConfiguredError(AstaltyError):
    """Raised when live Astalty credentials are missing."""


class AstaltyAPIError(AstaltyError):
    """Raised when Astalty API returns an error."""


class AstaltyDuplicateSyncError(AstaltyError):
    """Raised when a duplicate sync is attempted."""
