import hashlib
import hmac
import os

from copy import deepcopy
from bson import json_util


TOKEN_FIELD = "_validation_token"

METADATA_FIELDS = {
    "_id",
    "_profile_id",
    "_profile_version",
    "_revision",
    "_validation_policy",
    "_validation_token"
}


def extract_payload(document):

    return {
        key: deepcopy(value)
        for key, value in document.items()
        if key not in METADATA_FIELDS
    }


class TrustedValidationState:

    def __init__(self, secret_key, policy_version):

        if not isinstance(secret_key, bytes):
            raise TypeError("Secret key must be bytes")

        if len(secret_key) < 32:
            raise ValueError(
                "Secret key must contain at least 32 bytes"
            )

        self.secret_key = secret_key
        self.policy_version = policy_version

    @classmethod
    def from_environment(cls, policy_version):

        value = os.environ.get(
            "TPSMIV_VALIDATION_SECRET"
        )

        if not value:
            raise RuntimeError(
                "Validation secret is not configured"
            )

        return cls(
            bytes.fromhex(value),
            policy_version
        )

    def canonical_bytes(self, document):

        unsigned = {
            key: value
            for key, value in document.items()
            if key != TOKEN_FIELD
        }

        return json_util.dumps(
            unsigned,
            json_options=(
                json_util.CANONICAL_JSON_OPTIONS
            ),
            sort_keys=True,
            separators=(",", ":")
        ).encode("utf-8")

    def generate_token(self, document):

        return hmac.new(
            self.secret_key,
            self.canonical_bytes(document),
            hashlib.sha256
        ).hexdigest()

    def issue(
        self,
        payload,
        document_id,
        profile_id,
        profile_version,
        revision
    ):

        if not isinstance(payload, dict):
            raise TypeError("Payload must be a dictionary")

        if METADATA_FIELDS.intersection(payload):
            raise ValueError(
                "Payload contains reserved metadata"
            )

        if profile_id not in ("P01", "P02", "P03"):
            raise ValueError("Unknown profile")

        if type(profile_version) is not int:
            raise ValueError("Invalid profile version")

        if profile_version < 1:
            raise ValueError("Invalid profile version")

        if type(revision) is not int or revision < 1:
            raise ValueError("Invalid revision")

        document = deepcopy(payload)

        document["_id"] = document_id
        document["_profile_id"] = profile_id
        document["_profile_version"] = profile_version
        document["_revision"] = revision
        document["_validation_policy"] = (
            self.policy_version
        )

        document[TOKEN_FIELD] = (
            self.generate_token(document)
        )

        return document

    def verify(
        self,
        document,
        expected_profile_id,
        expected_profile_version
    ):

        if not isinstance(document, dict):
            return False, "invalid_document"

        required = METADATA_FIELDS

        if not required.issubset(document):
            return False, "missing_metadata"

        if document["_profile_id"] != expected_profile_id:
            return False, "profile_changed"

        if (
            type(document["_profile_version"]) is not int
            or document["_profile_version"]
            != expected_profile_version
        ):
            return False, "profile_version_changed"

        if (
            document["_validation_policy"]
            != self.policy_version
        ):
            return False, "policy_changed"

        revision = document["_revision"]

        if type(revision) is not int or revision < 1:
            return False, "invalid_revision"

        token = document[TOKEN_FIELD]

        if not isinstance(token, str):
            return False, "invalid_token_type"

        if len(token) != 64:
            return False, "invalid_token_length"

        if any(
            char not in "0123456789abcdef"
            for char in token
        ):
            return False, "invalid_token_format"

        try:

            expected = self.generate_token(document)

        except (TypeError, ValueError, OverflowError):

            return False, "serialization_error"

        if not hmac.compare_digest(token, expected):

            return False, "token_mismatch"

        return True, None
