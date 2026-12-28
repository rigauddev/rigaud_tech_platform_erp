from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CRMSettingsUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_enabled: bool = Field(..., description="Habilita o CRM para a empresa atual.")


class CRMSettingsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenant_id: UUID
    is_enabled: bool
    configured: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None
