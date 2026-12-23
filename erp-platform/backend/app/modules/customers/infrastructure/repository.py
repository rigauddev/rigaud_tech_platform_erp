from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.customers.domain.entities import CustomerStatus, CustomerType
from app.modules.customers.infrastructure.models import CustomerModel


class SQLAlchemyCustomerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, customer: CustomerModel) -> CustomerModel:
        self.session.add(customer)
        await self.session.flush()
        return customer

    async def get_by_id(self, customer_id: UUID, *, tenant_id: UUID) -> CustomerModel | None:
        result = await self.session.execute(
            select(CustomerModel).where(
                CustomerModel.id == customer_id,
                CustomerModel.tenant_id == tenant_id,
                CustomerModel.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def exists_by_document(
        self, document: str, *, tenant_id: UUID, exclude_id: UUID | None = None
    ) -> bool:
        statement = select(CustomerModel.id).where(
            CustomerModel.tenant_id == tenant_id,
            CustomerModel.document == document,
            CustomerModel.deleted_at.is_(None),
        )
        if exclude_id:
            statement = statement.where(CustomerModel.id != exclude_id)
        return (await self.session.execute(statement)).scalar_one_or_none() is not None

    async def list(
        self,
        *,
        tenant_id: UUID,
        page: int,
        page_size: int,
        search: str | None,
        customer_type: CustomerType | None,
        status: CustomerStatus | None,
    ) -> tuple[list[CustomerModel], int]:
        filters = [CustomerModel.tenant_id == tenant_id, CustomerModel.deleted_at.is_(None)]
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(
                    CustomerModel.display_name.ilike(term),
                    CustomerModel.legal_name.ilike(term),
                    CustomerModel.document.ilike(term),
                    CustomerModel.email.ilike(term),
                )
            )
        if customer_type:
            filters.append(CustomerModel.customer_type == customer_type)
        if status:
            filters.append(CustomerModel.status == status)
        base = select(CustomerModel).where(*filters)
        total = int(
            (
                await self.session.execute(select(func.count()).select_from(base.subquery()))
            ).scalar_one()
        )
        result = await self.session.execute(
            base.order_by(CustomerModel.display_name, CustomerModel.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total
