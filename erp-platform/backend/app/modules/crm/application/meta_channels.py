from __future__ import annotations

import hashlib
import hmac
import json
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.application.mfa_services import SecretEncryptionService
from app.modules.crm.infrastructure.inbox_models import CRMChannelAccountModel
from app.modules.crm.infrastructure.meta_models import (
    CRMMetaChannelCredentialModel,
    CRMMetaWebhookEventModel,
)

SUPPORTED_PROVIDERS = {"WHATSAPP", "INSTAGRAM"}


def normalize_provider(provider: str) -> str:
    value = provider.strip().upper()
    if value not in SUPPORTED_PROVIDERS:
        raise ValueError("Unsupported Meta provider")
    return value


def hash_verify_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_signature(payload: bytes, signature: str | None, app_secret: str) -> bool:
    if not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(app_secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature.removeprefix("sha256="), expected)


def extract_event_id(payload: dict) -> str:
    event_id = payload.get("event_id") or payload.get("id")
    if event_id:
        return str(event_id)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return f"payload:{hashlib.sha256(raw).hexdigest()}"


def extract_account_ids(payload: dict) -> set[str]:
    values: set[str] = set()
    metadata = payload.get("metadata")
    if isinstance(metadata, dict):
        for key in ("phone_number_id", "business_account_id", "instagram_business_account_id"):
            if metadata.get(key):
                values.add(str(metadata[key]))
    for entry in payload.get("entry", []):
        if isinstance(entry, dict) and entry.get("id"):
            values.add(str(entry["id"]))
    return values


class MetaChannelsService:
    def __init__(self, session: AsyncSession, encryption: SecretEncryptionService | None = None):
        self.session = session
        self.encryption = encryption or SecretEncryptionService()

    async def configure(
        self, *, tenant_id: UUID, actor_id: UUID, data: dict
    ) -> tuple[CRMChannelAccountModel, CRMMetaChannelCredentialModel]:
        provider = normalize_provider(data["provider"])
        channel = await self.session.scalar(
            select(CRMChannelAccountModel).where(
                CRMChannelAccountModel.tenant_id == tenant_id,
                CRMChannelAccountModel.provider == provider,
                CRMChannelAccountModel.external_account_id == data["external_account_id"],
            )
        )
        if channel is None:
            channel = CRMChannelAccountModel(
                tenant_id=tenant_id,
                provider=provider,
                display_name=data["display_name"],
                external_account_id=data["external_account_id"],
                created_by=actor_id,
                updated_by=actor_id,
            )
            self.session.add(channel)
            await self.session.flush()
        credential = await self.session.scalar(
            select(CRMMetaChannelCredentialModel).where(
                CRMMetaChannelCredentialModel.channel_account_id == channel.id
            )
        )
        if credential is None:
            credential = CRMMetaChannelCredentialModel(
                tenant_id=tenant_id, channel_account_id=channel.id
            )
            self.session.add(credential)
        credential.encrypted_access_token = self.encryption.encrypt(data["access_token"])
        credential.encrypted_app_secret = self.encryption.encrypt(data["app_secret"])
        credential.verify_token_hash = hash_verify_token(data["verify_token"])
        credential.graph_api_version = data.get("graph_api_version", "v27.0")
        credential.updated_by = actor_id
        channel.status = "PENDING"
        channel.is_active = False
        channel.updated_by = actor_id
        await self.session.flush()
        return channel, credential

    async def list_channels(
        self, tenant_id: UUID
    ) -> list[tuple[CRMChannelAccountModel, CRMMetaChannelCredentialModel]]:
        result = await self.session.execute(
            select(CRMChannelAccountModel, CRMMetaChannelCredentialModel)
            .join(
                CRMMetaChannelCredentialModel,
                CRMMetaChannelCredentialModel.channel_account_id == CRMChannelAccountModel.id,
            )
            .where(CRMChannelAccountModel.tenant_id == tenant_id)
            .order_by(CRMChannelAccountModel.created_at.desc())
        )
        return list(result.all())

    async def verify_subscription(self, provider: str, verify_token: str) -> bool:
        provider = normalize_provider(provider)
        credentials = await self.session.scalars(
            select(CRMMetaChannelCredentialModel)
            .join(
                CRMChannelAccountModel,
                CRMChannelAccountModel.id == CRMMetaChannelCredentialModel.channel_account_id,
            )
            .where(
                CRMChannelAccountModel.provider == provider,
            )
        )
        expected = hash_verify_token(verify_token)
        return any(hmac.compare_digest(item.verify_token_hash, expected) for item in credentials)

    async def receive_webhook(
        self, provider: str, raw_payload: bytes, signature: str | None
    ) -> tuple[bool, str]:
        provider = normalize_provider(provider)
        try:
            payload = json.loads(raw_payload)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return False, "invalid_payload"
        candidates = await self.session.execute(
            select(CRMChannelAccountModel, CRMMetaChannelCredentialModel)
            .join(
                CRMMetaChannelCredentialModel,
                CRMMetaChannelCredentialModel.channel_account_id == CRMChannelAccountModel.id,
            )
            .where(
                CRMChannelAccountModel.provider == provider,
            )
        )
        account_ids = extract_account_ids(payload)
        for channel, credential in candidates.all():
            if account_ids and channel.external_account_id not in account_ids:
                continue
            app_secret = self.encryption.decrypt(credential.encrypted_app_secret)
            if not verify_signature(raw_payload, signature, app_secret):
                continue
            event = CRMMetaWebhookEventModel(
                tenant_id=channel.tenant_id,
                channel_account_id=channel.id,
                provider=provider,
                external_event_id=extract_event_id(payload),
                payload=payload,
                status="RECEIVED",
            )
            self.session.add(event)
            credential.last_webhook_at = datetime.now(UTC)
            try:
                await self.session.flush()
            except IntegrityError:
                await self.session.rollback()
                return True, "duplicate"
            return True, "received"
        return False, "invalid_signature"
