from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import settings
from app.modules.auth.infrastructure.models import (
    AuthSessionModel,
    AuthUserModel,
    MfaRecoveryCodeModel,
    UserMfaMethodModel,
)
from app.modules.categories.domain.entities import CategoryStatus
from app.modules.categories.infrastructure.models import CategoryModel
from app.modules.companies.domain.entities import (
    AccessScope,
    BranchRole,
    BranchStatus,
    CompanyRole,
    CompanyStatus,
    MembershipStatus,
)
from app.modules.companies.infrastructure.models import (
    BranchMembershipModel,
    BranchModel,
    CompanyMembershipModel,
    CompanyModel,
)
from app.modules.inventory.domain.entities import (
    WarehouseLocationStatus,
    WarehouseStatus,
    WarehouseZoneStatus,
)
from app.modules.inventory.infrastructure.models import (
    InventoryAdjustmentModel,
    InventoryBalanceModel,
    InventoryMovementModel,
    InventoryReservationModel,
    ReceivingDocumentModel,
    ReceivingItemModel,
    WarehouseLocationModel,
    WarehouseModel,
    WarehouseZoneModel,
)
from app.modules.products.domain.entities import ProductStatus
from app.modules.products.infrastructure.models import ProductModel
from app.modules.restaurant.domain.entities import (
    RestaurantMenuAvailabilityStatus,
    RestaurantSectorType,
    RestaurantStaffRole,
    RestaurantStaffStatus,
    RestaurantTableShape,
    RestaurantTableStatus,
)
from app.modules.restaurant.infrastructure.models import (
    RestaurantFloorModel,
    RestaurantMenuAvailabilityModel,
    RestaurantSectorModel,
    RestaurantStaffModel,
    RestaurantTableModel,
)
from app.modules.support.infrastructure.models import (
    SupportAccountMembershipModel,
    SupportAgentSkillModel,
    SupportBusinessHoursModel,
    SupportCategoryModel,
    SupportCustomerAccountModel,
    SupportEquipmentModel,
    SupportEstimateModel,
    SupportIndividualIdentityModel,
    SupportMessageModel,
    SupportRepairUpdateModel,
    SupportResponseTargetModel,
    SupportStaffRoleModel,
    SupportTicketAssignmentModel,
    SupportTicketModel,
)
from app.modules.users.domain.entities import UserStatus
from app.security.passwords import hash_password
from app.shared.demo.data import (
    DEMO_PASSWORD,
    DEMO_SCENARIOS,
    PLATFORM_COMPANY,
    PLATFORM_USERS,
    RESETTABLE_TENANT_SLUGS,
    RESTAURANT_BRANCHES,
    RESTAURANT_CATEGORIES,
    RESTAURANT_COMPANY,
    RESTAURANT_RECEIVING_DOCUMENTS,
    RESTAURANT_USERS,
    RESTAURANT_WAREHOUSE_LOCATIONS,
    RESTAURANT_WAREHOUSE_ZONES,
    RESTAURANT_WAREHOUSES,
    RETAIL_BRANCHES,
    RETAIL_CATEGORIES,
    RETAIL_COMPANY,
    RETAIL_RECEIVING_DOCUMENTS,
    RETAIL_USERS,
    RETAIL_WAREHOUSE_LOCATIONS,
    RETAIL_WAREHOUSE_ZONES,
    RETAIL_WAREHOUSES,
    SUPPORT_BUSINESS_ACCOUNT_NAME,
    SUPPORT_BUSINESS_ADMIN_EMAIL,
    SUPPORT_BUSINESS_REQUESTER_EMAIL,
    SUPPORT_BUSINESS_TICKET_TITLE,
    SUPPORT_INDIVIDUAL_ACCOUNT_NAME,
    SUPPORT_INDIVIDUAL_EMAIL,
    SUPPORT_INDIVIDUAL_TICKET_TITLE,
    SUPPORT_STAFF_EMAIL,
    DemoBranch,
    DemoCategory,
    DemoCompany,
    DemoProduct,
    DemoReceivingDocument,
    DemoUser,
    DemoWarehouse,
    DemoWarehouseLocation,
    DemoWarehouseZone,
    restaurant_products,
    retail_products,
)


@dataclass
class DemoSeedSummary:
    mode: str
    companies: int = 0
    branches: int = 0
    users: int = 0
    memberships: int = 0
    branch_memberships: int = 0
    warehouses: int = 0
    warehouse_zones: int = 0
    warehouse_locations: int = 0
    receiving_documents: int = 0
    receiving_items: int = 0
    categories: int = 0
    products: int = 0
    support_accounts: int = 0
    support_individual_identities: int = 0
    support_staff_roles: int = 0
    support_categories: int = 0
    support_tickets: int = 0
    support_messages: int = 0
    support_equipment: int = 0
    support_repairs: int = 0
    support_estimates: int = 0
    deleted_rows: int = 0

    def as_dict(self) -> dict[str, int | str]:
        return asdict(self)


class DemoSeeder:
    def __init__(self, session: AsyncSession, password: str = DEMO_PASSWORD) -> None:
        self.session = session
        self.password_hash = hash_password(password)

    async def status(self) -> dict[str, int | str | dict[str, int]]:
        return {
            "mode": "status",
            "companies": await self._count(CompanyModel),
            "branches": await self._count(BranchModel),
            "users": await self._count(AuthUserModel),
            "memberships": await self._count(CompanyMembershipModel),
            "branch_memberships": await self._count(BranchMembershipModel),
            "warehouses": await self._count(WarehouseModel),
            "warehouse_zones": await self._count(WarehouseZoneModel),
            "warehouse_locations": await self._count(WarehouseLocationModel),
            "receiving_documents": await self._count(ReceivingDocumentModel),
            "receiving_items": await self._count(ReceivingItemModel),
            "categories": await self._count(CategoryModel),
            "products": await self._count(ProductModel),
            "support_accounts": await self._count(SupportCustomerAccountModel),
            "support_individual_identities": await self._count(SupportIndividualIdentityModel),
            "support_staff_roles": await self._count(SupportStaffRoleModel),
            "support_categories": await self._count(SupportCategoryModel),
            "support_tickets": await self._count(SupportTicketModel),
            "support_messages": await self._count(SupportMessageModel),
            "support_equipment": await self._count(SupportEquipmentModel),
            "support_repairs": await self._count(SupportRepairUpdateModel),
            "support_estimates": await self._count(SupportEstimateModel),
            "scenarios": {key: len(value) for key, value in DEMO_SCENARIOS.items()},
        }

    async def scenarios(self) -> dict[str, object]:
        return {
            "mode": "scenarios",
            "status": "planned",
            "items": DEMO_SCENARIOS,
            "message": "Cenarios operacionais serao materializados quando os modulos existirem.",
        }

    async def seed_all(self) -> DemoSeedSummary:
        await self.seed_platform()
        restaurant = await self.seed_restaurant()
        retail = await self.seed_retail()
        return DemoSeedSummary(
            mode="all",
            companies=1 + restaurant.companies + retail.companies,
            branches=restaurant.branches + retail.branches,
            users=len(PLATFORM_USERS) + restaurant.users + retail.users,
            memberships=len(PLATFORM_USERS) + restaurant.memberships + retail.memberships,
            branch_memberships=restaurant.branch_memberships + retail.branch_memberships,
            warehouses=restaurant.warehouses + retail.warehouses,
            warehouse_zones=restaurant.warehouse_zones + retail.warehouse_zones,
            warehouse_locations=restaurant.warehouse_locations + retail.warehouse_locations,
            receiving_documents=restaurant.receiving_documents + retail.receiving_documents,
            receiving_items=restaurant.receiving_items + retail.receiving_items,
            categories=restaurant.categories + retail.categories,
            products=restaurant.products + retail.products,
        )

    async def seed_platform(self) -> DemoSeedSummary:
        company = await self._ensure_company(PLATFORM_COMPANY)
        users = await self._ensure_users(company, PLATFORM_USERS)
        await self.session.commit()
        return DemoSeedSummary(
            mode="platform",
            companies=1,
            users=len(users),
            memberships=len(users),
        )

    async def seed_restaurant(self) -> DemoSeedSummary:
        company = await self._ensure_company(RESTAURANT_COMPANY)
        branches = await self._ensure_branches(company, RESTAURANT_BRANCHES)
        warehouses = await self._ensure_warehouses(company.id, branches, RESTAURANT_WAREHOUSES)
        zones = await self._ensure_warehouse_zones(
            company.id,
            branches,
            warehouses,
            RESTAURANT_WAREHOUSE_ZONES,
        )
        locations = await self._ensure_warehouse_locations(
            company.id,
            branches,
            warehouses,
            zones,
            RESTAURANT_WAREHOUSE_LOCATIONS,
        )
        users = await self._ensure_users(company, RESTAURANT_USERS)
        branch_memberships = await self._ensure_branch_memberships(users, branches)
        categories = await self._ensure_categories(company.id, RESTAURANT_CATEGORIES)
        products = await self._ensure_products(company.id, restaurant_products())
        receiving = await self._ensure_receiving_documents(
            company.id,
            branches,
            warehouses,
            products,
            RESTAURANT_RECEIVING_DOCUMENTS,
        )
        await self._ensure_restaurant_tables(company.id, branches)
        await self._ensure_restaurant_sectors(company.id, branches)
        await self._ensure_restaurant_staff(company.id, branches)
        await self._ensure_restaurant_menu_availability(company.id, branches, products)
        await self.session.commit()
        return DemoSeedSummary(
            mode="restaurant",
            companies=1,
            branches=len(branches),
            users=len(users),
            memberships=len(users),
            branch_memberships=branch_memberships,
            warehouses=len(warehouses),
            warehouse_zones=len(zones),
            warehouse_locations=len(locations),
            receiving_documents=len(receiving),
            receiving_items=sum(len(document.items) for document in receiving),
            categories=len(categories),
            products=len(products),
        )

    async def seed_retail(self) -> DemoSeedSummary:
        company = await self._ensure_company(RETAIL_COMPANY)
        branches = await self._ensure_branches(company, RETAIL_BRANCHES)
        warehouses = await self._ensure_warehouses(company.id, branches, RETAIL_WAREHOUSES)
        zones = await self._ensure_warehouse_zones(
            company.id,
            branches,
            warehouses,
            RETAIL_WAREHOUSE_ZONES,
        )
        locations = await self._ensure_warehouse_locations(
            company.id,
            branches,
            warehouses,
            zones,
            RETAIL_WAREHOUSE_LOCATIONS,
        )
        users = await self._ensure_users(company, RETAIL_USERS)
        branch_memberships = await self._ensure_branch_memberships(users, branches)
        categories = await self._ensure_categories(company.id, RETAIL_CATEGORIES)
        products = await self._ensure_products(company.id, retail_products())
        receiving = await self._ensure_receiving_documents(
            company.id,
            branches,
            warehouses,
            products,
            RETAIL_RECEIVING_DOCUMENTS,
        )
        await self.session.commit()
        return DemoSeedSummary(
            mode="retail",
            companies=1,
            branches=len(branches),
            users=len(users),
            memberships=len(users),
            branch_memberships=branch_memberships,
            warehouses=len(warehouses),
            warehouse_zones=len(zones),
            warehouse_locations=len(locations),
            receiving_documents=len(receiving),
            receiving_items=sum(len(document.items) for document in receiving),
            categories=len(categories),
            products=len(products),
        )

    async def seed_support(self) -> DemoSeedSummary:
        service_tenant_id = settings.support_service_tenant_id
        if service_tenant_id is None:
            raise ValueError(
                "Configure SUPPORT_SERVICE_TENANT_ID before seeding support demo data."
            )
        service_company = await self.session.get(CompanyModel, service_tenant_id)
        if (
            service_company is None
            or service_company.slug != PLATFORM_COMPANY.slug
            or not service_company.is_active
        ):
            raise ValueError(
                "SUPPORT_SERVICE_TENANT_ID must identify the active Rigaud platform company."
            )

        staff_data = next(user for user in PLATFORM_USERS if user.email == SUPPORT_STAFF_EMAIL)
        staff_user = (await self._ensure_users(service_company, (staff_data,)))[0]
        customer_company = await self._ensure_company(RESTAURANT_COMPANY)
        business_users = await self._ensure_users(
            customer_company,
            tuple(
                user
                for user in RESTAURANT_USERS
                if user.email in {SUPPORT_BUSINESS_ADMIN_EMAIL, SUPPORT_BUSINESS_REQUESTER_EMAIL}
            ),
        )
        business_admin = next(
            user for user in business_users if user.email == SUPPORT_BUSINESS_ADMIN_EMAIL
        )
        business_requester = next(
            user for user in business_users if user.email == SUPPORT_BUSINESS_REQUESTER_EMAIL
        )

        business_account = await self._ensure_support_account(
            service_tenant_id,
            account_type="BUSINESS",
            display_name=SUPPORT_BUSINESS_ACCOUNT_NAME,
            erp_tenant_id=customer_company.id,
        )
        individual_account = await self._ensure_support_account(
            service_tenant_id,
            account_type="INDIVIDUAL",
            display_name=SUPPORT_INDIVIDUAL_ACCOUNT_NAME,
            erp_tenant_id=None,
        )
        individual_identity = (
            await self.session.execute(
                select(SupportIndividualIdentityModel).where(
                    SupportIndividualIdentityModel.tenant_id == service_tenant_id,
                    SupportIndividualIdentityModel.email == SUPPORT_INDIVIDUAL_EMAIL,
                )
            )
        ).scalar_one_or_none()
        if individual_identity is None:
            individual_identity = SupportIndividualIdentityModel(
                tenant_id=service_tenant_id,
                customer_account_id=individual_account.id,
                email=SUPPORT_INDIVIDUAL_EMAIL,
                password_hash=self.password_hash,
                display_name=SUPPORT_INDIVIDUAL_ACCOUNT_NAME,
            )
            self.session.add(individual_identity)
        individual_identity.customer_account_id = individual_account.id
        individual_identity.password_hash = self.password_hash
        individual_identity.display_name = SUPPORT_INDIVIDUAL_ACCOUNT_NAME
        individual_identity.is_active = True
        individual_identity.email_verified_at = individual_identity.created_at or datetime.now(UTC)
        individual_identity.email_verification_code_hash = None
        individual_identity.email_verification_expires_at = None
        individual_identity.email_verification_last_sent_at = None
        individual_identity.email_verification_attempts = 0
        await self.session.flush()

        for user, role, can_view_history in (
            (business_admin, "business_admin", True),
            (business_requester, "business_requester", False),
        ):
            membership = (
                await self.session.execute(
                    select(SupportAccountMembershipModel).where(
                        SupportAccountMembershipModel.tenant_id == service_tenant_id,
                        SupportAccountMembershipModel.erp_user_id == user.id,
                    )
                )
            ).scalar_one_or_none()
            if membership is None:
                membership = SupportAccountMembershipModel(
                    tenant_id=service_tenant_id,
                    customer_account_id=business_account.id,
                    erp_user_id=user.id,
                    erp_tenant_id=customer_company.id,
                    role=role,
                    can_view_account_history=can_view_history,
                )
                self.session.add(membership)
            membership.customer_account_id = business_account.id
            membership.erp_tenant_id = customer_company.id
            membership.role = role
            membership.can_view_account_history = can_view_history
            membership.is_active = True

        staff_role = (
            await self.session.execute(
                select(SupportStaffRoleModel).where(
                    SupportStaffRoleModel.tenant_id == service_tenant_id,
                    SupportStaffRoleModel.erp_user_id == staff_user.id,
                )
            )
        ).scalar_one_or_none()
        if staff_role is None:
            staff_role = SupportStaffRoleModel(
                tenant_id=service_tenant_id,
                erp_user_id=staff_user.id,
                erp_tenant_id=service_company.id,
                role="support_agent",
            )
            self.session.add(staff_role)
        staff_role.erp_tenant_id = service_company.id
        staff_role.role = "support_agent"
        staff_role.is_active = True
        await self.session.flush()

        categories: list[SupportCategoryModel] = []
        for code, name, description in (
            (
                "ERP",
                "Sistema ERP",
                "Suporte de uso, configuração e dúvidas nos módulos da Rigaud Tech Platform ERP.",
            ),
            (
                "EQUIPMENT",
                "Equipamentos",
                "Diagnóstico e manutenção de computadores e periféricos, com orçamento e acompanhamento no chamado.",
            ),
        ):
            category = (
                await self.session.execute(
                    select(SupportCategoryModel).where(
                        SupportCategoryModel.tenant_id == service_tenant_id,
                        SupportCategoryModel.code == code,
                    )
                )
            ).scalar_one_or_none()
            if category is None:
                category = SupportCategoryModel(
                    tenant_id=service_tenant_id,
                    code=code,
                    name=name,
                    description=description,
                )
                self.session.add(category)
            category.name = name
            category.description = description
            category.is_active = True
            await self.session.flush()
            categories.append(category)
            skill = (
                await self.session.execute(
                    select(SupportAgentSkillModel).where(
                        SupportAgentSkillModel.tenant_id == service_tenant_id,
                        SupportAgentSkillModel.erp_user_id == staff_user.id,
                        SupportAgentSkillModel.category_id == category.id,
                    )
                )
            ).scalar_one_or_none()
            if skill is None:
                self.session.add(
                    SupportAgentSkillModel(
                        tenant_id=service_tenant_id,
                        erp_user_id=staff_user.id,
                        category_id=category.id,
                    )
                )

        equipment = (
            await self.session.execute(
                select(SupportEquipmentModel).where(
                    SupportEquipmentModel.tenant_id == service_tenant_id,
                    SupportEquipmentModel.customer_account_id == individual_account.id,
                    SupportEquipmentModel.serial_number == "DEMO-NOTEBOOK-001",
                )
            )
        ).scalar_one_or_none()
        if equipment is None:
            equipment = SupportEquipmentModel(
                tenant_id=service_tenant_id,
                customer_account_id=individual_account.id,
                description="Notebook Acer Aspire 5",
                serial_number="DEMO-NOTEBOOK-001",
            )
            self.session.add(equipment)
        equipment.description = "Notebook Acer Aspire 5"
        equipment.status = "DIAGNOSIS"
        await self.session.flush()

        now = datetime.now(UTC)
        business_ticket = await self._ensure_support_ticket(
            tenant_id=service_tenant_id,
            account_id=business_account.id,
            category_id=categories[0].id,
            title=SUPPORT_BUSINESS_TICKET_TITLE,
            description="O cadastro de produto não salva a unidade de medida selecionada.",
            priority="HIGH",
            status="IN_PROGRESS",
            requester_erp_user_id=business_requester.id,
            assigned_to_user_id=staff_user.id,
            created_by=business_requester.id,
            system_area="Produtos",
            equipment_id=None,
            now=now,
        )
        individual_ticket = await self._ensure_support_ticket(
            tenant_id=service_tenant_id,
            account_id=individual_account.id,
            category_id=categories[1].id,
            title=SUPPORT_INDIVIDUAL_TICKET_TITLE,
            description="O notebook não liga depois de uma queda de energia.",
            priority="NORMAL",
            status="AWAITING_ESTIMATE_APPROVAL",
            requester_identity_id=individual_identity.id,
            assigned_to_user_id=staff_user.id,
            created_by=individual_identity.id,
            system_area=None,
            equipment_id=equipment.id,
            now=now,
        )

        for ticket, account, requester_id, requester_kind, requester_body, staff_body in (
            (
                business_ticket,
                business_account,
                business_requester.id,
                "erp",
                "A unidade de medida desaparece ao salvar o produto.",
                "Estamos verificando a validação do cadastro.",
            ),
            (
                individual_ticket,
                individual_account,
                individual_identity.id,
                "support_individual",
                "O equipamento não apresenta luz ou som ao pressionar o botão.",
                "O diagnóstico identificou uma possível falha na fonte. O orçamento está disponível para aprovação.",
            ),
        ):
            await self._ensure_support_assignment(
                service_tenant_id, account.id, ticket.id, staff_user.id
            )
            await self._ensure_support_message(
                service_tenant_id,
                account.id,
                ticket.id,
                requester_id,
                requester_kind,
                requester_body,
            )
            await self._ensure_support_message(
                service_tenant_id,
                account.id,
                ticket.id,
                staff_user.id,
                "erp",
                staff_body,
            )

        repair = (
            await self.session.execute(
                select(SupportRepairUpdateModel).where(
                    SupportRepairUpdateModel.tenant_id == service_tenant_id,
                    SupportRepairUpdateModel.ticket_id == individual_ticket.id,
                    SupportRepairUpdateModel.stage == "DIAGNOSIS",
                )
            )
        ).scalar_one_or_none()
        if repair is None:
            repair = SupportRepairUpdateModel(
                tenant_id=service_tenant_id,
                customer_account_id=individual_account.id,
                ticket_id=individual_ticket.id,
                equipment_id=equipment.id,
                stage="DIAGNOSIS",
                description="A fonte de alimentação precisa ser substituída.",
                parts_note="Fonte compatível: aguardando aprovação do orçamento.",
                created_by_id=staff_user.id,
                created_by=staff_user.id,
            )
            self.session.add(repair)

        estimate = (
            await self.session.execute(
                select(SupportEstimateModel).where(
                    SupportEstimateModel.tenant_id == service_tenant_id,
                    SupportEstimateModel.ticket_id == individual_ticket.id,
                    SupportEstimateModel.version == 1,
                )
            )
        ).scalar_one_or_none()
        if estimate is None:
            estimate = SupportEstimateModel(
                tenant_id=service_tenant_id,
                customer_account_id=individual_account.id,
                ticket_id=individual_ticket.id,
                version=1,
                description="Substituição da fonte de alimentação e testes do equipamento.",
                amount=Decimal("850.00"),
                currency="BRL",
                created_by_id=staff_user.id,
                created_by=staff_user.id,
            )
            self.session.add(estimate)

        for category, priority, target_minutes in (
            (categories[0], "HIGH", 60),
            (categories[1], "NORMAL", 240),
        ):
            target = (
                await self.session.execute(
                    select(SupportResponseTargetModel).where(
                        SupportResponseTargetModel.tenant_id == service_tenant_id,
                        SupportResponseTargetModel.category_id == category.id,
                        SupportResponseTargetModel.priority == priority,
                    )
                )
            ).scalar_one_or_none()
            if target is None:
                self.session.add(
                    SupportResponseTargetModel(
                        tenant_id=service_tenant_id,
                        category_id=category.id,
                        priority=priority,
                        target_minutes=target_minutes,
                        created_by=staff_user.id,
                    )
                )
            else:
                target.target_minutes = target_minutes

        for weekday in range(5):
            hours = (
                await self.session.execute(
                    select(SupportBusinessHoursModel).where(
                        SupportBusinessHoursModel.tenant_id == service_tenant_id,
                        SupportBusinessHoursModel.weekday == weekday,
                        SupportBusinessHoursModel.window_index == 0,
                    )
                )
            ).scalar_one_or_none()
            if hours is None:
                self.session.add(
                    SupportBusinessHoursModel(
                        tenant_id=service_tenant_id,
                        weekday=weekday,
                        window_index=0,
                        opens_at=time(9),
                        closes_at=time(17),
                        created_by=staff_user.id,
                    )
                )
            else:
                hours.opens_at = time(9)
                hours.closes_at = time(17)

        await self.session.commit()
        return DemoSeedSummary(
            mode="support",
            companies=2,
            users=3,
            memberships=3,
            support_accounts=2,
            support_individual_identities=1,
            support_staff_roles=1,
            support_categories=2,
            support_tickets=2,
            support_messages=4,
            support_equipment=1,
            support_repairs=1,
            support_estimates=1,
        )

    async def reset(self) -> DemoSeedSummary:
        deleted_rows = await self._reset_support_demo_accounts()
        tenant_ids = (
            (
                await self.session.execute(
                    select(CompanyModel.id).where(CompanyModel.slug.in_(RESETTABLE_TENANT_SLUGS))
                )
            )
            .scalars()
            .all()
        )
        if not tenant_ids:
            await self.session.commit()
            return DemoSeedSummary(mode="reset", deleted_rows=deleted_rows)

        user_ids = (
            (
                await self.session.execute(
                    select(AuthUserModel.id).where(AuthUserModel.tenant_id.in_(tenant_ids))
                )
            )
            .scalars()
            .all()
        )
        membership_ids = (
            (
                await self.session.execute(
                    select(CompanyMembershipModel.id).where(
                        CompanyMembershipModel.tenant_id.in_(tenant_ids)
                    )
                )
            )
            .scalars()
            .all()
        )

        deleted_rows += await self._delete_where(
            AuthSessionModel, AuthSessionModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            UserMfaMethodModel, UserMfaMethodModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            MfaRecoveryCodeModel, MfaRecoveryCodeModel.tenant_id.in_(tenant_ids)
        )
        if membership_ids:
            deleted_rows += await self._delete_where(
                BranchMembershipModel,
                BranchMembershipModel.company_membership_id.in_(membership_ids),
            )
        deleted_rows += await self._delete_where(
            CompanyMembershipModel,
            CompanyMembershipModel.tenant_id.in_(tenant_ids),
        )
        deleted_rows += await self._delete_where(
            InventoryReservationModel, InventoryReservationModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            InventoryAdjustmentModel, InventoryAdjustmentModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            InventoryMovementModel, InventoryMovementModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            InventoryBalanceModel, InventoryBalanceModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            ReceivingDocumentModel, ReceivingDocumentModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            WarehouseLocationModel, WarehouseLocationModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            WarehouseZoneModel, WarehouseZoneModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            WarehouseModel, WarehouseModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            RestaurantMenuAvailabilityModel,
            RestaurantMenuAvailabilityModel.tenant_id.in_(tenant_ids),
        )
        deleted_rows += await self._delete_where(
            RestaurantStaffModel, RestaurantStaffModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            RestaurantTableModel, RestaurantTableModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            RestaurantSectorModel, RestaurantSectorModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            RestaurantFloorModel, RestaurantFloorModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            ProductModel, ProductModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(
            CategoryModel, CategoryModel.tenant_id.in_(tenant_ids)
        )
        deleted_rows += await self._delete_where(BranchModel, BranchModel.tenant_id.in_(tenant_ids))
        if user_ids:
            deleted_rows += await self._delete_where(AuthUserModel, AuthUserModel.id.in_(user_ids))
        deleted_rows += await self._delete_where(CompanyModel, CompanyModel.id.in_(tenant_ids))
        await self.session.commit()
        return DemoSeedSummary(mode="reset", deleted_rows=deleted_rows)

    async def _ensure_support_account(
        self,
        tenant_id: UUID,
        *,
        account_type: str,
        display_name: str,
        erp_tenant_id: UUID | None,
    ) -> SupportCustomerAccountModel:
        account = (
            await self.session.execute(
                select(SupportCustomerAccountModel).where(
                    SupportCustomerAccountModel.tenant_id == tenant_id,
                    SupportCustomerAccountModel.account_type == account_type,
                    SupportCustomerAccountModel.display_name == display_name,
                )
            )
        ).scalar_one_or_none()
        if account is None:
            account = SupportCustomerAccountModel(
                tenant_id=tenant_id,
                account_type=account_type,
                display_name=display_name,
                erp_tenant_id=erp_tenant_id,
            )
            self.session.add(account)
        account.display_name = display_name
        account.erp_tenant_id = erp_tenant_id
        account.is_active = True
        await self.session.flush()
        return account

    async def _ensure_support_ticket(
        self,
        *,
        tenant_id: UUID,
        account_id: UUID,
        category_id: UUID,
        title: str,
        description: str,
        priority: str,
        status: str,
        requester_erp_user_id: UUID | None = None,
        requester_identity_id: UUID | None = None,
        assigned_to_user_id: UUID,
        created_by: UUID,
        system_area: str | None,
        equipment_id: UUID | None,
        now: datetime,
    ) -> SupportTicketModel:
        ticket = (
            await self.session.execute(
                select(SupportTicketModel).where(
                    SupportTicketModel.tenant_id == tenant_id,
                    SupportTicketModel.customer_account_id == account_id,
                    SupportTicketModel.title == title,
                )
            )
        ).scalar_one_or_none()
        if ticket is None:
            ticket = SupportTicketModel(
                tenant_id=tenant_id,
                customer_account_id=account_id,
                category_id=category_id,
                title=title,
                description=description,
                priority=priority,
                created_by=created_by,
            )
            self.session.add(ticket)
        ticket.category_id = category_id
        ticket.title = title
        ticket.description = description
        ticket.priority = priority
        ticket.status = status
        ticket.requester_erp_user_id = requester_erp_user_id
        ticket.requester_identity_id = requester_identity_id
        ticket.assigned_to_user_id = assigned_to_user_id
        ticket.system_area = system_area
        ticket.equipment_id = equipment_id
        ticket.created_at = now - timedelta(minutes=30)
        ticket.first_response_at = now - timedelta(minutes=20)
        ticket.first_response_due_at = now + timedelta(minutes=60 if priority == "HIGH" else 240)
        ticket.updated_by = assigned_to_user_id
        await self.session.flush()
        return ticket

    async def _ensure_support_assignment(
        self,
        tenant_id: UUID,
        account_id: UUID,
        ticket_id: UUID,
        assigned_to_user_id: UUID,
    ) -> None:
        assignment = (
            await self.session.execute(
                select(SupportTicketAssignmentModel).where(
                    SupportTicketAssignmentModel.tenant_id == tenant_id,
                    SupportTicketAssignmentModel.ticket_id == ticket_id,
                    SupportTicketAssignmentModel.assigned_to_user_id == assigned_to_user_id,
                )
            )
        ).scalar_one_or_none()
        if assignment is None:
            self.session.add(
                SupportTicketAssignmentModel(
                    tenant_id=tenant_id,
                    customer_account_id=account_id,
                    ticket_id=ticket_id,
                    assigned_to_user_id=assigned_to_user_id,
                    changed_by_user_id=assigned_to_user_id,
                    reason="demo_seed",
                )
            )

    async def _ensure_support_message(
        self,
        tenant_id: UUID,
        account_id: UUID,
        ticket_id: UUID,
        actor_id: UUID,
        actor_kind: str,
        body: str,
    ) -> None:
        message = (
            await self.session.execute(
                select(SupportMessageModel).where(
                    SupportMessageModel.tenant_id == tenant_id,
                    SupportMessageModel.ticket_id == ticket_id,
                    SupportMessageModel.actor_id == actor_id,
                    SupportMessageModel.body == body,
                )
            )
        ).scalar_one_or_none()
        if message is None:
            self.session.add(
                SupportMessageModel(
                    tenant_id=tenant_id,
                    customer_account_id=account_id,
                    ticket_id=ticket_id,
                    actor_id=actor_id,
                    actor_kind=actor_kind,
                    body=body,
                    is_internal=False,
                    created_by=actor_id,
                )
            )

    async def _reset_support_demo_accounts(self) -> int:
        accounts = (
            (
                await self.session.execute(
                    select(SupportCustomerAccountModel).where(
                        SupportCustomerAccountModel.display_name.in_(
                            (SUPPORT_BUSINESS_ACCOUNT_NAME, SUPPORT_INDIVIDUAL_ACCOUNT_NAME)
                        )
                    )
                )
            )
            .scalars()
            .all()
        )
        if not accounts:
            return 0
        service_tenant_id = settings.support_service_tenant_id
        if service_tenant_id is None or any(
            account.tenant_id != service_tenant_id for account in accounts
        ):
            raise ValueError(
                "Set SUPPORT_SERVICE_TENANT_ID to the configured service tenant before resetting support demo data."
            )
        account_ids = [account.id for account in accounts]
        return await self._delete_where(
            SupportCustomerAccountModel,
            SupportCustomerAccountModel.id.in_(account_ids),
        )

    async def _ensure_company(self, data: DemoCompany) -> CompanyModel:
        company = (
            await self.session.execute(select(CompanyModel).where(CompanyModel.slug == data.slug))
        ).scalar_one_or_none()
        if company is None:
            company = CompanyModel()
            self.session.add(company)

        company.legal_name = data.legal_name
        company.trade_name = data.trade_name
        company.document = data.document
        company.email = data.email
        company.phone = data.phone
        company.slug = data.slug
        company.code = data.code
        company.status = CompanyStatus.ACTIVE
        company.timezone = "America/Sao_Paulo"
        company.locale = "pt-BR"
        company.currency = "BRL"
        company.is_active = True
        company.deleted_at = None
        await self.session.flush()
        return company

    async def _ensure_branches(
        self,
        company: CompanyModel,
        branches: Iterable[DemoBranch],
    ) -> list[BranchModel]:
        models: list[BranchModel] = []
        for data in branches:
            branch = (
                await self.session.execute(
                    select(BranchModel).where(
                        BranchModel.tenant_id == company.id,
                        BranchModel.code == data.code,
                    )
                )
            ).scalar_one_or_none()
            if branch is None:
                branch = BranchModel(tenant_id=company.id, code=data.code)
                self.session.add(branch)

            branch.name = data.name
            branch.legal_name = company.legal_name
            branch.trade_name = data.name
            branch.document = company.document if data.is_headquarters else None
            branch.branch_type = data.branch_type
            branch.status = BranchStatus.ACTIVE
            branch.is_headquarters = data.is_headquarters
            branch.timezone = "America/Sao_Paulo"
            branch.email = data.email
            branch.phone = data.phone
            branch.address = data.address
            branch.deleted_at = None
            models.append(branch)
        await self.session.flush()
        return models

    async def _ensure_users(
        self,
        company: CompanyModel,
        users: Iterable[DemoUser],
    ) -> list[AuthUserModel]:
        models: list[AuthUserModel] = []
        for data in users:
            user = (
                await self.session.execute(
                    select(AuthUserModel).where(
                        AuthUserModel.tenant_id == company.id,
                        func.lower(AuthUserModel.email) == data.email.lower(),
                    )
                )
            ).scalar_one_or_none()
            if user is None:
                user = AuthUserModel(
                    tenant_id=company.id,
                    tenant_slug=company.slug,
                    email=data.email.lower(),
                    password_hash=self.password_hash,
                )
                self.session.add(user)

            user.tenant_slug = company.slug
            user.first_name = data.first_name
            user.last_name = data.last_name
            user.display_name = data.display_name
            user.phone = data.phone
            user.status = UserStatus.ACTIVE
            user.is_active = True
            user.is_superuser = data.is_superuser
            user.must_change_password = False
            user.deleted_at = None
            await self.session.flush()
            await self._ensure_company_membership(company, user, data.company_role)
            models.append(user)
        return models

    async def _ensure_company_membership(
        self,
        company: CompanyModel,
        user: AuthUserModel,
        role: CompanyRole,
    ) -> CompanyMembershipModel:
        membership = (
            await self.session.execute(
                select(CompanyMembershipModel).where(
                    CompanyMembershipModel.user_id == user.id,
                    CompanyMembershipModel.tenant_id == company.id,
                )
            )
        ).scalar_one_or_none()
        if membership is None:
            membership = CompanyMembershipModel(user_id=user.id, tenant_id=company.id)
            self.session.add(membership)
        membership.role = role
        membership.status = MembershipStatus.ACTIVE
        membership.access_scope = AccessScope.ALL_BRANCHES
        membership.is_default = True
        await self.session.flush()
        return membership

    async def _ensure_branch_memberships(
        self,
        users: Iterable[AuthUserModel],
        branches: Iterable[BranchModel],
    ) -> int:
        count = 0
        branch_list = list(branches)
        for user in users:
            membership = (
                await self.session.execute(
                    select(CompanyMembershipModel).where(
                        CompanyMembershipModel.user_id == user.id,
                        CompanyMembershipModel.tenant_id == user.tenant_id,
                    )
                )
            ).scalar_one()
            for index, branch in enumerate(branch_list):
                branch_membership = (
                    await self.session.execute(
                        select(BranchMembershipModel).where(
                            BranchMembershipModel.company_membership_id == membership.id,
                            BranchMembershipModel.branch_id == branch.id,
                        )
                    )
                ).scalar_one_or_none()
                if branch_membership is None:
                    branch_membership = BranchMembershipModel(
                        company_membership_id=membership.id,
                        branch_id=branch.id,
                    )
                    self.session.add(branch_membership)
                branch_membership.role = (
                    BranchRole.BRANCH_MANAGER
                    if membership.role == CompanyRole.COMPANY_ADMIN
                    else BranchRole.BRANCH_OPERATOR
                )
                branch_membership.status = MembershipStatus.ACTIVE
                branch_membership.is_default = index == 0
                count += 1
        await self.session.flush()
        return count

    async def _ensure_warehouses(
        self,
        tenant_id: UUID,
        branches: Iterable[BranchModel],
        warehouses: Iterable[DemoWarehouse],
    ) -> list[WarehouseModel]:
        branch_by_code = {branch.code: branch for branch in branches}
        models: list[WarehouseModel] = []

        for data in warehouses:
            branch = branch_by_code[data.branch_code]
            warehouse = (
                await self.session.execute(
                    select(WarehouseModel).where(
                        WarehouseModel.tenant_id == tenant_id,
                        WarehouseModel.branch_id == branch.id,
                        WarehouseModel.code == data.code,
                    )
                )
            ).scalar_one_or_none()
            if warehouse is None:
                warehouse = WarehouseModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    code=data.code,
                )
                self.session.add(warehouse)

            if data.is_default:
                await self._clear_default_warehouse(tenant_id, branch.id, exclude=warehouse)

            warehouse.name = data.name
            warehouse.description = data.description
            warehouse.address = data.address
            warehouse.status = WarehouseStatus.ACTIVE
            warehouse.is_active = True
            warehouse.is_default = data.is_default
            warehouse.deleted_at = None
            models.append(warehouse)
        await self.session.flush()
        return models

    async def _clear_default_warehouse(
        self,
        tenant_id: UUID,
        branch_id: UUID,
        *,
        exclude: WarehouseModel,
    ) -> None:
        defaults = (
            (
                await self.session.execute(
                    select(WarehouseModel).where(
                        WarehouseModel.tenant_id == tenant_id,
                        WarehouseModel.branch_id == branch_id,
                        WarehouseModel.is_default.is_(True),
                        WarehouseModel.deleted_at.is_(None),
                    )
                )
            )
            .scalars()
            .all()
        )
        for default in defaults:
            if default.id != exclude.id:
                default.is_default = False

    async def _ensure_warehouse_zones(
        self,
        tenant_id: UUID,
        branches: Iterable[BranchModel],
        warehouses: Iterable[WarehouseModel],
        zones: Iterable[DemoWarehouseZone],
    ) -> list[WarehouseZoneModel]:
        branch_by_code = {branch.code: branch for branch in branches}
        warehouse_by_scope = {
            (warehouse.branch_id, warehouse.code): warehouse for warehouse in warehouses
        }
        models: list[WarehouseZoneModel] = []

        for data in zones:
            branch = branch_by_code[data.branch_code]
            warehouse = warehouse_by_scope[(branch.id, data.warehouse_code)]
            zone = (
                await self.session.execute(
                    select(WarehouseZoneModel).where(
                        WarehouseZoneModel.tenant_id == tenant_id,
                        WarehouseZoneModel.warehouse_id == warehouse.id,
                        WarehouseZoneModel.code == data.code,
                    )
                )
            ).scalar_one_or_none()
            if zone is None:
                zone = WarehouseZoneModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    warehouse_id=warehouse.id,
                    code=data.code,
                )
                self.session.add(zone)

            zone.name = data.name
            zone.description = data.description
            zone.type = data.type
            zone.color = data.color
            zone.icon = data.icon
            zone.sort_order = data.sort_order
            zone.is_receiving = data.is_receiving
            zone.is_shipping = data.is_shipping
            zone.is_storage = data.is_storage
            zone.is_production = data.is_production
            zone.is_quarantine = data.is_quarantine
            zone.status = WarehouseZoneStatus.ACTIVE
            zone.is_active = True
            zone.deleted_at = None
            models.append(zone)
        await self.session.flush()
        return models

    async def _ensure_warehouse_locations(
        self,
        tenant_id: UUID,
        branches: Iterable[BranchModel],
        warehouses: Iterable[WarehouseModel],
        zones: Iterable[WarehouseZoneModel],
        locations: Iterable[DemoWarehouseLocation],
    ) -> list[WarehouseLocationModel]:
        branch_by_code = {branch.code: branch for branch in branches}
        warehouse_by_scope = {
            (warehouse.branch_id, warehouse.code): warehouse for warehouse in warehouses
        }
        zone_by_scope = {(zone.warehouse_id, zone.code): zone for zone in zones}
        models: list[WarehouseLocationModel] = []

        for data in locations:
            branch = branch_by_code[data.branch_code]
            warehouse = warehouse_by_scope[(branch.id, data.warehouse_code)]
            zone = zone_by_scope[(warehouse.id, data.zone_code)]
            location = (
                await self.session.execute(
                    select(WarehouseLocationModel).where(
                        WarehouseLocationModel.tenant_id == tenant_id,
                        WarehouseLocationModel.warehouse_id == warehouse.id,
                        WarehouseLocationModel.code == data.code,
                    )
                )
            ).scalar_one_or_none()
            if location is None:
                location = WarehouseLocationModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    warehouse_id=warehouse.id,
                    zone_id=zone.id,
                    code=data.code,
                )
                self.session.add(location)

            location.zone_id = zone.id
            location.name = data.name
            location.alias = data.alias
            location.barcode = data.barcode
            location.qr_code = data.qr_code
            location.aisle = data.aisle
            location.rack = data.rack
            location.shelf = data.shelf
            location.level = data.level
            location.position = data.position
            location.capacity = data.capacity
            location.capacity_unit = data.capacity_unit
            location.allow_negative = data.allow_negative
            location.allow_mixed_items = data.allow_mixed_items
            location.allow_expired = data.allow_expired
            location.is_pick_location = data.is_pick_location
            location.is_receive_location = data.is_receive_location
            location.is_shipping_location = data.is_shipping_location
            location.is_default = data.is_default
            location.sort_order = data.sort_order
            location.status = WarehouseLocationStatus.ACTIVE
            location.is_active = True
            location.deleted_at = None
            models.append(location)
        await self.session.flush()
        return models

    async def _ensure_categories(
        self,
        tenant_id: UUID,
        categories: Iterable[DemoCategory],
    ) -> list[CategoryModel]:
        models: list[CategoryModel] = []
        for data in categories:
            category = (
                await self.session.execute(
                    select(CategoryModel).where(
                        CategoryModel.tenant_id == tenant_id,
                        CategoryModel.internal_code == data.internal_code,
                    )
                )
            ).scalar_one_or_none()
            if category is None:
                category = CategoryModel(tenant_id=tenant_id, internal_code=data.internal_code)
                self.session.add(category)

            category.parent_id = None
            category.name = data.name
            category.slug = data.slug
            category.description = data.description
            category.icon = data.icon
            category.color = data.color
            category.display_order = data.display_order
            category.status = CategoryStatus.ACTIVE
            category.is_active = True
            category.deleted_at = None
            models.append(category)
        await self.session.flush()
        return models

    async def _ensure_restaurant_tables(
        self, tenant_id: UUID, branches: Iterable[BranchModel]
    ) -> None:
        branch = next(branch for branch in branches if branch.code == "MATRIZ")
        floor = (
            await self.session.execute(
                select(RestaurantFloorModel).where(
                    RestaurantFloorModel.tenant_id == tenant_id,
                    RestaurantFloorModel.branch_id == branch.id,
                    RestaurantFloorModel.code == "SALAO",
                )
            )
        ).scalar_one_or_none()
        if floor is None:
            floor = RestaurantFloorModel(
                tenant_id=tenant_id, branch_id=branch.id, code="SALAO", name="Salão Principal"
            )
            self.session.add(floor)
            await self.session.flush()
        floor.is_active, floor.deleted_at = True, None
        for index in range(1, 11):
            number = str(index)
            table = (
                await self.session.execute(
                    select(RestaurantTableModel).where(
                        RestaurantTableModel.tenant_id == tenant_id,
                        RestaurantTableModel.floor_id == floor.id,
                        RestaurantTableModel.number == number,
                    )
                )
            ).scalar_one_or_none()
            if table is None:
                table = RestaurantTableModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    floor_id=floor.id,
                    number=number,
                    capacity=4,
                )
                self.session.add(table)
            table.position_x = ((index - 1) % 5) * 190 + 40
            table.position_y = ((index - 1) // 5) * 220 + 100
            table.width, table.height = 112, 76
            table.shape = (
                RestaurantTableShape.ROUND if index % 2 == 0 else RestaurantTableShape.SQUARE
            )
            table.status = RestaurantTableStatus.AVAILABLE
            # Preserve a QR code generated by an operator. Legacy demo URIs are
            # replaced with path-safe access tokens used by the public endpoint.
            if table.qr_code is None or table.qr_code.startswith("rigaud://"):
                table.qr_code = f"demo-table-{index}-access"
            table.is_active, table.deleted_at = True, None
        await self.session.flush()

    async def _ensure_restaurant_sectors(
        self, tenant_id: UUID, branches: Iterable[BranchModel]
    ) -> None:
        branch = next(branch for branch in branches if branch.code == "MATRIZ")
        floor = (
            await self.session.execute(
                select(RestaurantFloorModel).where(
                    RestaurantFloorModel.tenant_id == tenant_id,
                    RestaurantFloorModel.branch_id == branch.id,
                    RestaurantFloorModel.code == "SALAO",
                )
            )
        ).scalar_one_or_none()
        for sort_order, (code, name, sector_type, color, icon, active) in enumerate(
            (
                (
                    "SALAO",
                    "Salão Principal",
                    RestaurantSectorType.DINING_ROOM,
                    "#155EEF",
                    "table_restaurant",
                    True,
                ),
                ("VARANDA", "Varanda", RestaurantSectorType.OUTDOOR, "#16803C", "deck", True),
                ("BAR", "Bar", RestaurantSectorType.BAR, "#B54708", "local_bar", True),
                (
                    "VIP",
                    "Área VIP",
                    RestaurantSectorType.VIP,
                    "#6941C6",
                    "workspace_premium",
                    False,
                ),
            ),
            start=1,
        ):
            sector = (
                await self.session.execute(
                    select(RestaurantSectorModel).where(
                        RestaurantSectorModel.tenant_id == tenant_id,
                        RestaurantSectorModel.branch_id == branch.id,
                        RestaurantSectorModel.code == code,
                    )
                )
            ).scalar_one_or_none()
            if sector is None:
                sector = RestaurantSectorModel(
                    tenant_id=tenant_id, branch_id=branch.id, code=code, name=name, type=sector_type
                )
                self.session.add(sector)
            sector.floor_id = floor.id if floor and code == "SALAO" else None
            sector.name, sector.type, sector.color, sector.icon = name, sector_type, color, icon
            sector.sort_order, sector.is_active, sector.deleted_at = sort_order * 10, active, None
        await self.session.flush()

    async def _ensure_restaurant_staff(
        self, tenant_id: UUID, branches: Iterable[BranchModel]
    ) -> None:
        branch = next(branch for branch in branches if branch.code == "MATRIZ")
        sectors = {
            item.code: item
            for item in (
                await self.session.execute(
                    select(RestaurantSectorModel).where(
                        RestaurantSectorModel.tenant_id == tenant_id,
                        RestaurantSectorModel.branch_id == branch.id,
                    )
                )
            ).scalars()
        }
        for code, name, role, status, sector_code in (
            (
                "JOAO",
                "João Silva",
                RestaurantStaffRole.WAITER,
                RestaurantStaffStatus.SERVING,
                "SALAO",
            ),
            (
                "MARIA",
                "Maria Santos",
                RestaurantStaffRole.WAITER,
                RestaurantStaffStatus.SERVING,
                "VARANDA",
            ),
            (
                "CARLOS",
                "Carlos Lima",
                RestaurantStaffRole.ATTENDANT,
                RestaurantStaffStatus.PAUSED,
                "BAR",
            ),
            ("ANA", "Ana Souza", RestaurantStaffRole.MANAGER, RestaurantStaffStatus.SERVING, "VIP"),
            (
                "PEDRO",
                "Pedro Ferreira",
                RestaurantStaffRole.WAITER,
                RestaurantStaffStatus.SERVING,
                "SALAO",
            ),
            (
                "ROBERTA",
                "Roberta Costa",
                RestaurantStaffRole.ATTENDANT,
                RestaurantStaffStatus.PAUSED,
                "VARANDA",
            ),
        ):
            staff = (
                await self.session.execute(
                    select(RestaurantStaffModel).where(
                        RestaurantStaffModel.tenant_id == tenant_id,
                        RestaurantStaffModel.branch_id == branch.id,
                        RestaurantStaffModel.code == code,
                    )
                )
            ).scalar_one_or_none()
            if staff is None:
                staff = RestaurantStaffModel(
                    tenant_id=tenant_id, branch_id=branch.id, code=code, name=name, role=role
                )
                self.session.add(staff)
            staff.name, staff.role, staff.status = name, role, status
            staff.sector_id = sectors[sector_code].id
            staff.is_active, staff.deleted_at = True, None
        await self.session.flush()

    async def _ensure_restaurant_menu_availability(
        self, tenant_id: UUID, branches: Iterable[BranchModel], products: Iterable[ProductModel]
    ) -> None:
        branch = next(branch for branch in branches if branch.code == "MATRIZ")
        service_date = datetime.now(UTC).astimezone(ZoneInfo(branch.timezone)).date()
        product_by_code = {product.internal_code: product for product in products}
        for product_code, quantity, channels in (
            ("REST-PRD-001", 40, ["dining_room", "qr"]),
            ("REST-PRD-003", 28, ["dining_room", "qr", "delivery"]),
            ("REST-PRD-004", None, ["dining_room", "qr", "delivery"]),
            ("REST-PRD-006", 50, ["dining_room", "qr", "delivery"]),
        ):
            product = product_by_code.get(product_code)
            if product is None:
                continue
            item = (
                await self.session.execute(
                    select(RestaurantMenuAvailabilityModel).where(
                        RestaurantMenuAvailabilityModel.tenant_id == tenant_id,
                        RestaurantMenuAvailabilityModel.branch_id == branch.id,
                        RestaurantMenuAvailabilityModel.product_id == product.id,
                        RestaurantMenuAvailabilityModel.service_date == service_date,
                        RestaurantMenuAvailabilityModel.service_period == "lunch",
                    )
                )
            ).scalar_one_or_none()
            if item is None:
                item = RestaurantMenuAvailabilityModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    product_id=product.id,
                    service_date=service_date,
                    service_period="lunch",
                )
                self.session.add(item)
            item.channels = channels
            item.available_quantity = quantity
            item.sold_quantity = 0
            item.status = RestaurantMenuAvailabilityStatus.PUBLISHED
            item.is_active, item.deleted_at = True, None
        await self.session.flush()

    async def _ensure_products(
        self,
        tenant_id: UUID,
        products: Iterable[DemoProduct],
    ) -> list[ProductModel]:
        models: list[ProductModel] = []
        for data in products:
            product = (
                await self.session.execute(
                    select(ProductModel).where(
                        ProductModel.tenant_id == tenant_id,
                        ProductModel.internal_code == data.internal_code,
                    )
                )
            ).scalar_one_or_none()
            if product is None:
                product = ProductModel(tenant_id=tenant_id, internal_code=data.internal_code)
                self.session.add(product)

            product.name = data.name
            product.description = data.description
            product.barcode = None
            product.product_type = data.product_type
            product.unit_of_measure = data.unit_of_measure
            product.status = ProductStatus.ACTIVE
            product.sale_price = data.sale_price
            product.cost_price = data.cost_price
            product.main_image_url = None
            product.is_active = True
            product.is_available_for_sale = True
            product.deleted_at = None
            models.append(product)
        await self.session.flush()
        return models

    async def _ensure_receiving_documents(
        self,
        tenant_id: UUID,
        branches: Iterable[BranchModel],
        warehouses: Iterable[WarehouseModel],
        products: Iterable[ProductModel],
        documents: Iterable[DemoReceivingDocument],
    ) -> list[ReceivingDocumentModel]:
        branch_by_code = {branch.code: branch for branch in branches}
        warehouse_by_scope = {
            (warehouse.branch_id, warehouse.code): warehouse for warehouse in warehouses
        }
        product_by_code = {product.internal_code: product for product in products}
        models: list[ReceivingDocumentModel] = []

        for data in documents:
            branch = branch_by_code[data.branch_code]
            warehouse = warehouse_by_scope[(branch.id, data.warehouse_code)]
            document = (
                await self.session.execute(
                    select(ReceivingDocumentModel).where(
                        ReceivingDocumentModel.tenant_id == tenant_id,
                        ReceivingDocumentModel.branch_id == branch.id,
                        ReceivingDocumentModel.document_number == data.document_number,
                    )
                )
            ).scalar_one_or_none()
            if document is None:
                document = ReceivingDocumentModel(
                    tenant_id=tenant_id,
                    branch_id=branch.id,
                    warehouse_id=warehouse.id,
                    document_number=data.document_number,
                )
                self.session.add(document)

            document.warehouse_id = warehouse.id
            document.supplier_id = None
            document.document_type = data.document_type
            document.status = data.status
            document.expected_date = None
            document.received_date = None
            document.notes = data.notes
            document.deleted_at = None
            document.items = [
                ReceivingItemModel(
                    tenant_id=tenant_id,
                    product_id=product_by_code[item.product_internal_code].id,
                    ordered_quantity=item.ordered_quantity,
                    received_quantity=item.received_quantity,
                    damaged_quantity=item.damaged_quantity,
                    pending_quantity=(
                        item.ordered_quantity - item.received_quantity - item.damaged_quantity
                    ),
                    unit_cost=item.unit_cost,
                )
                for item in data.items
            ]
            models.append(document)
        await self.session.flush()
        return models

    async def _delete_where(self, model: type, *criteria: object) -> int:
        result = await self.session.execute(delete(model).where(*criteria))
        return result.rowcount or 0

    async def _count(self, model: type) -> int:
        return (await self.session.execute(select(func.count()).select_from(model))).scalar_one()
