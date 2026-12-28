from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.crm.infrastructure.sales_models import (
    CRMActivityModel,
    CRMLeadModel,
    CRMLeadSourceModel,
    CRMOpportunityModel,
    CRMOpportunityStageHistoryModel,
    CRMPipelineModel,
    CRMPipelineStageModel,
)


class CRMSalesService:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self.session = session
        self.tenant_id = tenant_id

    async def add_source(self, *, code: str, name: str, actor_id: UUID) -> CRMLeadSourceModel:
        source = CRMLeadSourceModel(
            tenant_id=self.tenant_id,
            code=code.strip().upper(),
            name=name.strip(),
            created_by=actor_id,
            updated_by=actor_id,
        )
        self.session.add(source)
        await self.session.flush()
        return source

    async def list_sources(self) -> list[CRMLeadSourceModel]:
        result = await self.session.execute(
            select(CRMLeadSourceModel)
            .where(CRMLeadSourceModel.tenant_id == self.tenant_id)
            .order_by(CRMLeadSourceModel.name)
        )
        return list(result.scalars().all())

    async def add_pipeline(
        self, *, name: str, stages: list[str], actor_id: UUID
    ) -> CRMPipelineModel:
        pipeline = CRMPipelineModel(
            tenant_id=self.tenant_id, name=name.strip(), created_by=actor_id, updated_by=actor_id
        )
        self.session.add(pipeline)
        await self.session.flush()
        for position, stage_name in enumerate(stages, start=1):
            self.session.add(
                CRMPipelineStageModel(
                    tenant_id=self.tenant_id,
                    pipeline_id=pipeline.id,
                    name=stage_name.strip(),
                    position=position,
                    created_by=actor_id,
                    updated_by=actor_id,
                )
            )
        await self.session.flush()
        return pipeline

    async def list_pipelines(self) -> list[tuple[CRMPipelineModel, list[CRMPipelineStageModel]]]:
        pipelines = list(
            (
                await self.session.execute(
                    select(CRMPipelineModel)
                    .where(CRMPipelineModel.tenant_id == self.tenant_id)
                    .order_by(CRMPipelineModel.name)
                )
            )
            .scalars()
            .all()
        )
        result = []
        for pipeline in pipelines:
            stages = list(
                (
                    await self.session.execute(
                        select(CRMPipelineStageModel)
                        .where(
                            CRMPipelineStageModel.tenant_id == self.tenant_id,
                            CRMPipelineStageModel.pipeline_id == pipeline.id,
                        )
                        .order_by(CRMPipelineStageModel.position)
                    )
                )
                .scalars()
                .all()
            )
            result.append((pipeline, stages))
        return result

    async def create_lead(self, *, data: dict, actor_id: UUID) -> CRMLeadModel:
        lead = CRMLeadModel(
            tenant_id=self.tenant_id, status="NEW", created_by=actor_id, updated_by=actor_id, **data
        )
        self.session.add(lead)
        await self.session.flush()
        return lead

    async def get_lead(self, lead_id: UUID) -> CRMLeadModel | None:
        return (
            await self.session.execute(
                select(CRMLeadModel).where(
                    CRMLeadModel.id == lead_id,
                    CRMLeadModel.tenant_id == self.tenant_id,
                    CRMLeadModel.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()

    async def list_leads(
        self, *, page: int, page_size: int, search: str | None, status: str | None
    ):
        query = select(CRMLeadModel).where(
            CRMLeadModel.tenant_id == self.tenant_id, CRMLeadModel.deleted_at.is_(None)
        )
        if status:
            query = query.where(CRMLeadModel.status == status)
        if search:
            query = query.where(CRMLeadModel.name.ilike(f"%{search.strip()}%"))
        items = list(
            (
                await self.session.execute(
                    query.order_by(CRMLeadModel.created_at.desc())
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            )
            .scalars()
            .all()
        )
        return items

    async def update_lead(self, lead: CRMLeadModel, data: dict, actor_id: UUID) -> CRMLeadModel:
        for key, value in data.items():
            if value is not None:
                setattr(lead, key, value)
        lead.updated_by = actor_id
        return lead

    async def create_opportunity(self, *, data: dict, actor_id: UUID) -> CRMOpportunityModel:
        opportunity = CRMOpportunityModel(
            tenant_id=self.tenant_id,
            status="OPEN",
            created_by=actor_id,
            updated_by=actor_id,
            **data,
        )
        self.session.add(opportunity)
        await self.session.flush()
        self.session.add(
            CRMOpportunityStageHistoryModel(
                tenant_id=self.tenant_id,
                opportunity_id=opportunity.id,
                to_stage_id=opportunity.stage_id,
                actor_user_id=actor_id,
            )
        )
        return opportunity

    async def list_opportunities(self, *, page: int, page_size: int, status: str | None):
        query = select(CRMOpportunityModel).where(
            CRMOpportunityModel.tenant_id == self.tenant_id,
            CRMOpportunityModel.deleted_at.is_(None),
        )
        if status:
            query = query.where(CRMOpportunityModel.status == status)
        return list(
            (
                await self.session.execute(
                    query.order_by(CRMOpportunityModel.created_at.desc())
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            )
            .scalars()
            .all()
        )

    async def move_opportunity(
        self,
        opportunity_id: UUID,
        *,
        stage_id: UUID,
        status: str | None,
        lost_reason: str | None,
        actor_id: UUID,
    ):
        opportunity = (
            await self.session.execute(
                select(CRMOpportunityModel).where(
                    CRMOpportunityModel.id == opportunity_id,
                    CRMOpportunityModel.tenant_id == self.tenant_id,
                    CRMOpportunityModel.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()
        if opportunity is None:
            return None
        previous = opportunity.stage_id
        opportunity.stage_id = stage_id
        if status:
            opportunity.status = status
        opportunity.lost_reason = lost_reason
        opportunity.updated_by = actor_id
        self.session.add(
            CRMOpportunityStageHistoryModel(
                tenant_id=self.tenant_id,
                opportunity_id=opportunity.id,
                from_stage_id=previous,
                to_stage_id=stage_id,
                actor_user_id=actor_id,
            )
        )
        return opportunity

    async def create_activity(self, *, data: dict, actor_id: UUID) -> CRMActivityModel:
        activity = CRMActivityModel(
            tenant_id=self.tenant_id, created_by=actor_id, updated_by=actor_id, **data
        )
        self.session.add(activity)
        await self.session.flush()
        return activity
