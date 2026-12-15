"""Compatibility facade for the old WeChat-only package name.

New code should import from :mod:`aitalksnow`.
"""

from aitalksnow import __version__

__all__ = ["__version__"]
