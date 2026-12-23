from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.crm.infrastructure.models import CRMSettingsModel


class SQLAlchemyCRMSettingsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_tenant(self, tenant_id: UUID) -> CRMSettingsModel | None:
        result = await self.session.execute(
            select(CRMSettingsModel).where(CRMSettingsModel.tenant_id == tenant_id)
        )
        return result.scalar_one_or_none()

    async def add(self, settings: CRMSettingsModel) -> CRMSettingsModel:
        self.session.add(settings)
        await self.session.flush()
        return settings
