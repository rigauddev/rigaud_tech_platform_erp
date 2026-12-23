import hashlib
import hmac

from app.modules.crm.application.meta_channels import (
    extract_account_ids,
    extract_event_id,
    hash_verify_token,
    normalize_provider,
    verify_signature,
)


def test_meta_signature_uses_sha256_app_secret():
    payload = b'{"entry":[{"id":"waba-1"}]}'
    secret = "app-secret"
    digest = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()

    assert verify_signature(payload, f"sha256={digest}", secret)
    assert not verify_signature(payload, "sha256=invalid", secret)
    assert not verify_signature(payload, None, secret)


def test_meta_payload_identifies_account_and_stable_event():
    payload = {"entry": [{"id": "waba-1"}], "event_id": "event-1"}

    assert extract_account_ids(payload) == {"waba-1"}
    assert extract_event_id(payload) == "event-1"


def test_meta_provider_is_normalized_and_rejects_unofficial_provider():
    assert normalize_provider("whatsapp") == "WHATSAPP"
    try:
        normalize_provider("WHATSAPP_WEB")
    except ValueError:
        pass
    else:
        raise AssertionError("unofficial provider must be rejected")


def test_verify_token_hash_is_one_way_sha256():
    assert hash_verify_token("verify-me") == hashlib.sha256(b"verify-me").hexdigest()
