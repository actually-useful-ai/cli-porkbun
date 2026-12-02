"""
Porkbun CLI - Domain and DNS management tool
"""

__version__ = "1.0.1"

from .api import DNS_TYPES, PorkbunAPI

__all__ = ["PorkbunAPI", "DNS_TYPES", "__version__"]
