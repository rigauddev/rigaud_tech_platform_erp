from __future__ import annotations

from collections.abc import Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.companies.infrastructure.models import CompanyModel


class SQLAlchemySupportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def scoped_statement(
        self,
        model: type[Any],
        tenant_id: UUID,
        *,
        customer_account_id: UUID | None = None,
        entity_id: UUID | None = None,
        where: Sequence[Any] = (),
        order_by: Sequence[Any] = (),
        for_update: bool = False,
    ) -> Select[Any]:
        statement = select(model).where(model.tenant_id == tenant_id, *where)
        if hasattr(model, "customer_account_id"):
            account_column = model.customer_account_id
            statement = statement.where(
                account_column == customer_account_id
                if customer_account_id is not None
                else account_column.is_not(None)
            )
        if entity_id is not None:
            statement = statement.where(model.id == entity_id)
        if order_by:
            statement = statement.order_by(*order_by)
        if for_update:
            statement = statement.with_for_update()
        return statement

    async def first(
        self,
        model: type[Any],
        tenant_id: UUID,
        *,
        customer_account_id: UUID | None = None,
        entity_id: UUID | None = None,
        where: Sequence[Any] = (),
        order_by: Sequence[Any] = (),
        for_update: bool = False,
    ) -> Any | None:
        statement = self.scoped_statement(
            model,
            tenant_id,
            customer_account_id=customer_account_id,
            entity_id=entity_id,
            where=where,
            order_by=order_by,
            for_update=for_update,
        ).limit(1)
        return await self.session.scalar(statement)

    async def list(
        self,
        model: type[Any],
        tenant_id: UUID,
        *,
        customer_account_id: UUID | None = None,
        where: Sequence[Any] = (),
        order_by: Sequence[Any] = (),
        limit: int | None = 500,
        offset: int = 0,
        for_update: bool = False,
    ) -> list[Any]:
        statement = self.scoped_statement(
            model,
            tenant_id,
            customer_account_id=customer_account_id,
            where=where,
            order_by=order_by,
            for_update=for_update,
        )
        if limit is not None:
            statement = statement.limit(limit)
        if offset:
            statement = statement.offset(offset)
        return list((await self.session.scalars(statement)).all())

    async def count(
        self,
        model: type[Any],
        tenant_id: UUID,
        *,
        customer_account_id: UUID | None = None,
        where: Sequence[Any] = (),
    ) -> int:
        statement = (
            select(func.count()).select_from(model).where(model.tenant_id == tenant_id, *where)
        )
        if hasattr(model, "customer_account_id"):
            statement = statement.where(
                model.customer_account_id == customer_account_id
                if customer_account_id is not None
                else model.customer_account_id.is_not(None)
            )
        return int(await self.session.scalar(statement) or 0)

    async def add(self, entity: Any, *, commit: bool = True) -> Any:
        self.session.add(entity)
        if commit:
            await self.session.commit()
            await self.session.refresh(entity)
        else:
            await self.session.flush()
        return entity

    async def commit(self) -> None:
        await self.session.commit()

    async def company_exists(self, company_id: UUID) -> bool:
        return (
            await self.session.scalar(
                select(CompanyModel.id).where(
                    CompanyModel.id == company_id,
                    CompanyModel.is_active.is_(True),
                )
            )
        ) is not None

    async def search_company_candidates(
        self, service_tenant_id: UUID, search: str
    ) -> list[CompanyModel]:
        statement = (
            select(CompanyModel)
            .where(
                CompanyModel.id != service_tenant_id,
                CompanyModel.is_active.is_(True),
                CompanyModel.deleted_at.is_(None),
                or_(
                    func.lower(CompanyModel.legal_name).contains(search),
                    func.lower(CompanyModel.trade_name).contains(search),
                    CompanyModel.document.contains(search),
                ),
            )
            .order_by(CompanyModel.trade_name, CompanyModel.legal_name)
            .limit(50)
        )
        return list((await self.session.scalars(statement)).all())
