import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, func, select

from app.core.settings import settings
from app.database.session import async_session_factory
from app.main import create_app
from app.modules.auth.infrastructure.models import (
    AuthSessionModel,
    AuthUserModel,
    MfaRecoveryCodeModel,
    UserMfaMethodModel,
)
from app.modules.categories.infrastructure.models import CategoryModel
from app.modules.companies.infrastructure.models import (
    BranchMembershipModel,
    BranchModel,
    CompanyMembershipModel,
    CompanyModel,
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
from app.modules.products.infrastructure.models import ProductModel
from app.modules.support.infrastructure.models import (
    SupportAccountMembershipModel,
    SupportAgentSkillModel,
    SupportAttachmentModel,
    SupportAuditEventModel,
    SupportBusinessHoursModel,
    SupportCategoryModel,
    SupportCustomerAccountModel,
    SupportEquipmentModel,
    SupportEstimateDecisionModel,
    SupportEstimateModel,
    SupportIndividualIdentityModel,
    SupportMessageModel,
    SupportRepairUpdateModel,
    SupportResponseTargetModel,
    SupportStaffRoleModel,
    SupportTicketAssignmentModel,
    SupportTicketModel,
)
from app.security.passwords import verify_password
from app.shared.demo.data import PLATFORM_SLUG, RESTAURANT_SLUG, RETAIL_SLUG
from app.shared.demo.service import DemoSeeder


@pytest_asyncio.fixture(autouse=True)
async def clean_demo_tables() -> None:
    async with async_session_factory() as session:
        await _clean(session)
        await session.commit()
    yield
    async with async_session_factory() as session:
        await _clean(session)
        await session.commit()


async def _clean(session) -> None:
    await session.execute(delete(SupportAuditEventModel))
    await session.execute(delete(SupportEstimateDecisionModel))
    await session.execute(delete(SupportEstimateModel))
    await session.execute(delete(SupportRepairUpdateModel))
    await session.execute(delete(SupportMessageModel))
    await session.execute(delete(SupportAttachmentModel))
    await session.execute(delete(SupportTicketAssignmentModel))
    await session.execute(delete(SupportTicketModel))
    await session.execute(delete(SupportEquipmentModel))
    await session.execute(delete(SupportAccountMembershipModel))
    await session.execute(delete(SupportIndividualIdentityModel))
    await session.execute(delete(SupportAgentSkillModel))
    await session.execute(delete(SupportStaffRoleModel))
    await session.execute(delete(SupportResponseTargetModel))
    await session.execute(delete(SupportBusinessHoursModel))
    await session.execute(delete(SupportCategoryModel))
    await session.execute(delete(SupportCustomerAccountModel))
    await session.execute(delete(AuthSessionModel))
    await session.execute(delete(UserMfaMethodModel))
    await session.execute(delete(MfaRecoveryCodeModel))
    await session.execute(delete(BranchMembershipModel))
    await session.execute(delete(CompanyMembershipModel))
    await session.execute(delete(InventoryReservationModel))
    await session.execute(delete(InventoryAdjustmentModel))
    await session.execute(delete(InventoryMovementModel))
    await session.execute(delete(InventoryBalanceModel))
    await session.execute(delete(ReceivingItemModel))
    await session.execute(delete(ReceivingDocumentModel))
    await session.execute(delete(WarehouseLocationModel))
    await session.execute(delete(WarehouseZoneModel))
    await session.execute(delete(WarehouseModel))
    await session.execute(delete(ProductModel))
    await session.execute(delete(CategoryModel))
    await session.execute(delete(BranchModel))
    await session.execute(delete(AuthUserModel))
    await session.execute(delete(CompanyModel))


async def count_rows(model) -> int:
    async with async_session_factory() as session:
        return (await session.execute(select(func.count()).select_from(model))).scalar_one()


@pytest_asyncio.fixture
async def demo_client() -> AsyncClient:
    app = create_app()
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        yield client


@pytest.mark.integration
@pytest.mark.asyncio
async def test_demo_seed_all_is_idempotent() -> None:
    async with async_session_factory() as session:
        first = await DemoSeeder(session).seed_all()

    assert first.as_dict() == {
        "mode": "all",
        "companies": 3,
        "branches": 5,
        "users": 18,
        "memberships": 18,
        "branch_memberships": 37,
        "warehouses": 10,
        "warehouse_zones": 9,
        "warehouse_locations": 9,
        "receiving_documents": 2,
        "receiving_items": 4,
        "categories": 9,
        "products": 130,
        "support_accounts": 0,
        "support_individual_identities": 0,
        "support_staff_roles": 0,
        "support_categories": 0,
        "support_tickets": 0,
        "support_messages": 0,
        "support_equipment": 0,
        "support_repairs": 0,
        "support_estimates": 0,
        "deleted_rows": 0,
    }

    counts_after_first = {
        "companies": await count_rows(CompanyModel),
        "branches": await count_rows(BranchModel),
        "users": await count_rows(AuthUserModel),
        "memberships": await count_rows(CompanyMembershipModel),
        "branch_memberships": await count_rows(BranchMembershipModel),
        "warehouses": await count_rows(WarehouseModel),
        "warehouse_zones": await count_rows(WarehouseZoneModel),
        "warehouse_locations": await count_rows(WarehouseLocationModel),
        "receiving_documents": await count_rows(ReceivingDocumentModel),
        "receiving_items": await count_rows(ReceivingItemModel),
        "categories": await count_rows(CategoryModel),
        "products": await count_rows(ProductModel),
    }

    async with async_session_factory() as session:
        await DemoSeeder(session).seed_all()

    counts_after_second = {
        "companies": await count_rows(CompanyModel),
        "branches": await count_rows(BranchModel),
        "users": await count_rows(AuthUserModel),
        "memberships": await count_rows(CompanyMembershipModel),
        "branch_memberships": await count_rows(BranchMembershipModel),
        "warehouses": await count_rows(WarehouseModel),
        "warehouse_zones": await count_rows(WarehouseZoneModel),
        "warehouse_locations": await count_rows(WarehouseLocationModel),
        "receiving_documents": await count_rows(ReceivingDocumentModel),
        "receiving_items": await count_rows(ReceivingItemModel),
        "categories": await count_rows(CategoryModel),
        "products": await count_rows(ProductModel),
    }
    assert counts_after_second == counts_after_first

    async with async_session_factory() as session:
        admin = (
            await session.execute(
                select(AuthUserModel).where(AuthUserModel.email == "admin@demo.local")
            )
        ).scalar_one()
    assert verify_password("123456", admin.password_hash)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_demo_support_seed_is_idempotent_without_promoting_platform_admin(
    monkeypatch,
) -> None:
    async with async_session_factory() as session:
        await DemoSeeder(session).seed_platform()
        platform = (
            await session.execute(select(CompanyModel).where(CompanyModel.slug == PLATFORM_SLUG))
        ).scalar_one()
        monkeypatch.setattr(settings, "support_service_tenant_id", platform.id)
        first = await DemoSeeder(session).seed_support()
        second = await DemoSeeder(session).seed_support()
        platform_admin = (
            await session.execute(
                select(AuthUserModel).where(
                    AuthUserModel.tenant_id == platform.id,
                    AuthUserModel.email == "platform@rigaudtech.com",
                )
            )
        ).scalar_one()
        platform_admin_id = platform_admin.id

    assert first.as_dict() == second.as_dict()
    assert first.support_accounts == 2
    assert first.support_individual_identities == 1
    assert first.support_staff_roles == 1
    assert first.support_categories == 2
    assert first.support_tickets == 2
    assert first.support_messages == 4
    assert first.support_equipment == 1
    assert first.support_repairs == 1
    assert first.support_estimates == 1
    assert await count_rows(SupportCustomerAccountModel) == 2
    assert await count_rows(SupportTicketModel) == 2
    assert await count_rows(SupportMessageModel) == 4
    assert await count_rows(SupportStaffRoleModel) == 1
    assert await count_rows(SupportAccountMembershipModel) == 2
    assert await count_rows(SupportAgentSkillModel) == 2
    assert await count_rows(SupportResponseTargetModel) == 2
    assert await count_rows(SupportBusinessHoursModel) == 5

    async with async_session_factory() as session:
        identity = (
            await session.execute(
                select(SupportIndividualIdentityModel).where(
                    SupportIndividualIdentityModel.email == "cliente.suporte@demo.local"
                )
            )
        ).scalar_one()
        admin_staff_role = (
            await session.execute(
                select(SupportStaffRoleModel).where(
                    SupportStaffRoleModel.erp_user_id == platform_admin_id
                )
            )
        ).scalar_one_or_none()
    assert verify_password("123456", identity.password_hash)
    assert identity.email_verified_at is not None
    async with async_session_factory() as session:
        catalog = (
            (
                await session.execute(
                    select(SupportCategoryModel).where(
                        SupportCategoryModel.tenant_id == settings.support_service_tenant_id
                    )
                )
            )
            .scalars()
            .all()
        )
    assert {item.code for item in catalog} == {"ERP", "EQUIPMENT"}
    assert all(item.description for item in catalog)
    assert admin_staff_role is None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_demo_reset_preserves_platform_tenant(monkeypatch) -> None:
    async with async_session_factory() as session:
        await DemoSeeder(session).seed_all()
        platform = (
            await session.execute(select(CompanyModel).where(CompanyModel.slug == PLATFORM_SLUG))
        ).scalar_one()
        monkeypatch.setattr(settings, "support_service_tenant_id", platform.id)
        await DemoSeeder(session).seed_support()
        summary = await DemoSeeder(session).reset()

    assert summary.deleted_rows > 0
    assert await count_rows(SupportCustomerAccountModel) == 0

    async with async_session_factory() as session:
        slugs = (
            (await session.execute(select(CompanyModel.slug).order_by(CompanyModel.slug)))
            .scalars()
            .all()
        )
    assert slugs == [PLATFORM_SLUG]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_demo_segment_seeds_can_run_independently() -> None:
    async with async_session_factory() as session:
        restaurant = await DemoSeeder(session).seed_restaurant()
        retail = await DemoSeeder(session).seed_retail()

    assert restaurant.products == 50
    assert retail.products == 80
    assert restaurant.warehouses == 6
    assert retail.warehouses == 4
    assert restaurant.warehouse_zones == 5
    assert retail.warehouse_zones == 4
    assert restaurant.warehouse_locations == 5
    assert retail.warehouse_locations == 4
    assert restaurant.receiving_documents == 1
    assert retail.receiving_documents == 1
    assert restaurant.receiving_items == 2
    assert retail.receiving_items == 2

    async with async_session_factory() as session:
        demo_slugs = (
            (
                await session.execute(
                    select(CompanyModel.slug)
                    .where(CompanyModel.slug.in_((RESTAURANT_SLUG, RETAIL_SLUG)))
                    .order_by(CompanyModel.slug)
                )
            )
            .scalars()
            .all()
        )
    assert demo_slugs == [RETAIL_SLUG, RESTAURANT_SLUG]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_demo_api_installs_reports_and_resets(demo_client: AsyncClient) -> None:
    install = await demo_client.get("/api/v1/demo/install")
    assert install.status_code == 200
    assert install.json()["code"] == "DEMO_INSTALLED"
    assert install.json()["warehouses"] == 10
    assert install.json()["warehouse_zones"] == 9
    assert install.json()["warehouse_locations"] == 9
    assert install.json()["receiving_documents"] == 2
    assert install.json()["receiving_items"] == 4
    assert install.json()["products"] == 130

    status = await demo_client.get("/api/v1/demo/status")
    assert status.status_code == 200
    assert status.json()["companies"] == 3
    assert status.json()["warehouses"] == 10
    assert status.json()["warehouse_zones"] == 9
    assert status.json()["warehouse_locations"] == 9
    assert status.json()["receiving_documents"] == 2
    assert status.json()["receiving_items"] == 4
    assert status.json()["scenarios"]["restaurant"] == 4

    scenarios = await demo_client.get("/api/v1/demo/scenarios")
    assert scenarios.status_code == 200
    assert scenarios.json()["data"]["status"] == "planned"

    reset = await demo_client.get("/api/v1/demo/reset")
    assert reset.status_code == 200
    assert reset.json()["code"] == "DEMO_RESET"
