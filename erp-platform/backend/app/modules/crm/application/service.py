from dataclasses import dataclass
from uuid import UUID

from app.modules.crm.infrastructure.models import CRMSettingsModel
from app.modules.crm.infrastructure.repository import SQLAlchemyCRMSettingsRepository


@dataclass(frozen=True)
class CRMSettingsUpdate:
    is_enabled: bool


class CRMSettingsService:
    def __init__(self, repository: SQLAlchemyCRMSettingsRepository) -> None:
        self.repository = repository

    async def get(self, *, tenant_id: UUID) -> CRMSettingsModel | None:
        return await self.repository.get_by_tenant(tenant_id)

    async def upsert(
        self, *, tenant_id: UUID, actor_id: UUID, update: CRMSettingsUpdate
    ) -> tuple[CRMSettingsModel, bool]:
        settings = await self.repository.get_by_tenant(tenant_id)
        created = settings is None
        if settings is None:
            settings = CRMSettingsModel(
                tenant_id=tenant_id,
                is_enabled=update.is_enabled,
                created_by=actor_id,
                updated_by=actor_id,
            )
            await self.repository.add(settings)
        else:
            settings.is_enabled = update.is_enabled
            settings.updated_by = actor_id
        return settings, created
