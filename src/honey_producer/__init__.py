"""
KERI Honey Producer POC

A proof of concept demonstrating KERI-based identity and credential
management for small honey producers.
"""

__version__ = "0.1.0"
__author__ = "KERI POC Team"

from .producer_identity import ProducerIdentity
from .credential_issuer import CredentialIssuer
from .credential_verifier import CredentialVerifier

__all__ = [
    "ProducerIdentity",
    "CredentialIssuer",
    "CredentialVerifier",
]
