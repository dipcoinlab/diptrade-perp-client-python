from .interfaces import *
from sui_utils import Signer
import hashlib
import json


class OnboardingSigner(Signer):
    def __init__(self):
        super().__init__()

    @staticmethod
    def _message_bytes(msg, timestamp=None, encoding="utf-8"):
        msg_dict = {"onboardingUrl": msg}
        if timestamp is not None:
            msg_dict["timestamp"] = int(timestamp)
        message = json.dumps(msg_dict, separators=(",", ":"), ensure_ascii=False)
        return message.encode(encoding)

    def create_signature(self, msg, private_key, encoding="utf-8", timestamp=None):
        """
        Signs the message.
        Inputs:
            - msg: the message to be signed
            - private_key: the signer's private key
            - timestamp: Unix timestamp in milliseconds included in the login message
        Returns:
            - str: signed msg hash
        """
        msg_bytearray = bytearray(
            self._message_bytes(msg, timestamp=timestamp, encoding=encoding)
        )
        intent = bytearray()
        intent.extend([3, 0, 0, len(msg_bytearray)])
        intent = intent + msg_bytearray

        hash = hashlib.blake2b(intent, digest_size=32)
        return self.sign_hash(hash.digest(), private_key)

    def create_wallet_signature(self, msg, wallet, timestamp=None):
        payload = self._message_bytes(msg, timestamp=timestamp)
        return wallet.sign_message(payload)
