import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/presentation/login_screen.dart';
import '../../features/auth/presentation/forgot_password_screen.dart';
import '../../features/auth/mfa/presentation/mfa_settings_screen.dart';
import '../../features/auth/mfa/presentation/mfa_verify_screen.dart';
import '../../features/audit/presentation/audit_detail_screen.dart';
import '../../features/audit/presentation/audit_list_screen.dart';
import '../../features/categories/presentation/category_detail_screen.dart';
import '../../features/categories/presentation/category_form_screen.dart';
import '../../features/categories/presentation/category_list_screen.dart';
import '../../features/crm/presentation/crm_foundation_screen.dart';
import '../../features/companies/presentation/company_detail_screen.dart';
import '../../features/companies/presentation/company_form_screen.dart';
import '../../features/companies/presentation/company_list_screen.dart';
import '../../features/dashboard/presentation/dashboard_screen.dart';
import '../../features/demo/presentation/demo_dashboard_screen.dart';
import '../../features/inventory/presentation/inventory_screen.dart';
import '../../features/not_found/presentation/not_found_screen.dart';
import '../../features/products/presentation/product_detail_screen.dart';
import '../../features/products/presentation/product_form_screen.dart';
import '../../features/products/presentation/product_list_screen.dart';
import '../../features/receiving_documents/presentation/receiving_document_detail_screen.dart';
import '../../features/receiving_documents/presentation/receiving_document_form_screen.dart';
import '../../features/receiving_documents/presentation/receiving_document_list_screen.dart';
import '../../features/restaurant/presentation/restaurant_tables_screen.dart';
import '../../features/restaurant/presentation/restaurant_sectors_screen.dart';
import '../../features/restaurant/presentation/restaurant_sector_form_screen.dart';
import '../../features/restaurant/presentation/restaurant_staff_screen.dart';
import '../../features/restaurant/presentation/restaurant_menu_availability_screen.dart';
import '../../features/restaurant/presentation/restaurant_online_menu_screen.dart';
import '../../features/restaurant/presentation/restaurant_table_qr_codes_screen.dart';
import '../../features/restaurant/data/restaurant_sector_remote_data_source.dart';
import '../../features/splash/presentation/splash_screen.dart';
import '../../features/support/presentation/support_login_screen.dart';
import '../../features/support/presentation/support_registration_screen.dart';
import '../../features/support/presentation/support_services_screen.dart';
import '../../features/support/presentation/support_portal_screen.dart';
import '../../features/support/presentation/support_team_screen.dart';
import '../../features/support/presentation/support_management_screen.dart';
import '../../features/support/presentation/support_ticket_create_screen.dart';
import '../../features/support/presentation/support_ticket_detail_screen.dart';
import '../../features/support/presentation/support_reports_screen.dart';
import '../../features/users/presentation/user_detail_screen.dart';
import '../../features/users/presentation/user_form_screen.dart';
import '../../features/users/presentation/user_list_screen.dart';
import '../../features/users/presentation/user_password_screens.dart';
import '../../features/warehouse_locations/presentation/warehouse_location_detail_screen.dart';
import '../../features/warehouse_locations/presentation/warehouse_location_form_screen.dart';
import '../../features/warehouse_locations/presentation/warehouse_location_list_screen.dart';
import '../../features/warehouse_zones/presentation/warehouse_zone_detail_screen.dart';
import '../../features/warehouse_zones/presentation/warehouse_zone_form_screen.dart';
import '../../features/warehouse_zones/presentation/warehouse_zone_list_screen.dart';
import '../../features/warehouses/presentation/warehouse_detail_screen.dart';
import '../../features/warehouses/presentation/warehouse_form_screen.dart';
import '../../features/warehouses/presentation/warehouse_list_screen.dart';
import 'app_routes.dart';
import 'route_guard.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final guard = RouteGuard(
    enabled: ref.watch(authGuardEnabledProvider),
    isAuthenticated: ref.watch(isAuthenticatedProvider),
    isSuperuser: ref.watch(isSuperuserProvider),
  );

  return GoRouter(
    initialLocation: AppRoutes.login,
    redirect: (context, state) => guard.redirect(state.uri.path),
    errorBuilder: (context, state) => const NotFoundScreen(),
    routes: [
      GoRoute(
        path: AppRoutes.splash,
        builder: (context, state) => const SplashScreen(),
      ),
      GoRoute(
        path: AppRoutes.login,
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: AppRoutes.forgotPassword,
        builder: (context, state) => const ForgotPasswordScreen(),
      ),
      GoRoute(
        path: AppRoutes.mfaVerify,
        builder: (context, state) => const MfaVerifyScreen(),
      ),
      GoRoute(
        path: AppRoutes.dashboard,
        builder: (context, state) => const DashboardScreen(),
      ),
      GoRoute(
        path: AppRoutes.crm,
        builder: (context, state) => const CrmFoundationScreen(),
      ),
      GoRoute(
        path: AppRoutes.crmLeads,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Leads'),
      ),
      GoRoute(
        path: AppRoutes.crmPipelines,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Funis'),
      ),
      GoRoute(
        path: AppRoutes.crmOpportunities,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Oportunidades'),
      ),
      GoRoute(
        path: AppRoutes.crmActivities,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Atividades'),
      ),
      GoRoute(
        path: AppRoutes.crmInbox,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Caixa de entrada'),
      ),
      GoRoute(
        path: AppRoutes.crmQuickReplies,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Respostas rápidas'),
      ),
      GoRoute(
        path: AppRoutes.crmChannels,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Canais'),
      ),
      GoRoute(
        path: AppRoutes.crmReports,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Relatórios'),
      ),
      GoRoute(
        path: AppRoutes.crmSettings,
        builder: (context, state) =>
            const CrmFoundationScreen(section: 'Configurações'),
      ),
      GoRoute(
        path: AppRoutes.companies,
        builder: (context, state) => const CompanyListScreen(),
      ),
      GoRoute(
        path: AppRoutes.companyCreate,
        builder: (context, state) => const CompanyFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.currentCompany,
        builder: (context, state) => const CurrentCompanyScreen(),
      ),
      GoRoute(
        path: '${AppRoutes.companies}/:companyId',
        builder: (context, state) => CompanyDetailScreen(
          companyId: state.pathParameters['companyId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.companies}/:companyId/edit',
        builder: (context, state) =>
            CompanyFormScreen(companyId: state.pathParameters['companyId']),
      ),
      GoRoute(
        path: AppRoutes.users,
        builder: (context, state) => const UserListScreen(),
      ),
      GoRoute(
        path: AppRoutes.userCreate,
        builder: (context, state) => const UserFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.currentUser,
        builder: (context, state) => const CurrentUserProfileScreen(),
      ),
      GoRoute(
        path: AppRoutes.changeMyPassword,
        builder: (context, state) => const ChangeMyPasswordScreen(),
      ),
      GoRoute(
        path: AppRoutes.mfaSettings,
        builder: (context, state) => const MfaSettingsScreen(),
      ),
      GoRoute(
        path: AppRoutes.products,
        builder: (context, state) => const ProductListScreen(),
      ),
      GoRoute(
        path: AppRoutes.productCreate,
        builder: (context, state) => const ProductFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.categories,
        builder: (context, state) => const CategoryListScreen(),
      ),
      GoRoute(
        path: AppRoutes.inventory,
        builder: (context, state) => const InventoryScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouses,
        builder: (context, state) => const WarehouseListScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouseCreate,
        builder: (context, state) => const WarehouseFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouseZones,
        builder: (context, state) => const WarehouseZoneListScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouseZoneCreate,
        builder: (context, state) => const WarehouseZoneFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouseLocations,
        builder: (context, state) => const WarehouseLocationListScreen(),
      ),
      GoRoute(
        path: AppRoutes.warehouseLocationCreate,
        builder: (context, state) => const WarehouseLocationFormScreen(),
      ),
      GoRoute(
        path: AppRoutes.restaurantStaff,
        builder: (context, state) => const RestaurantStaffScreen(),
      ),
      GoRoute(
        path: AppRoutes.restaurantMenuAvailability,
        builder: (context, state) => const RestaurantMenuAvailabilityScreen(),
      ),
      GoRoute(
        path: AppRoutes.restaurantOnlineMenu,
        builder: (context, state) => RestaurantOnlineMenuScreen(
          qrCode: state.uri.queryParameters['qr_code'] ?? '',
        ),
      ),
      GoRoute(
        path: AppRoutes.restaurantTableQrCodes,
        builder: (context, state) => const RestaurantTableQrCodesScreen(),
      ),
      GoRoute(
        path: AppRoutes.restaurantSectorCreate,
        builder: (context, state) => const RestaurantSectorFormScreen(),
      ),
      GoRoute(
        path: '${AppRoutes.restaurantSectors}/:sectorId/edit',
        builder: (context, state) => RestaurantSectorFormScreen(
          sector: state.extra as RestaurantSector?,
        ),
      ),
      GoRoute(
        path: AppRoutes.restaurantSectors,
        builder: (context, state) => const RestaurantSectorsScreen(),
      ),
      GoRoute(
        path: AppRoutes.restaurantTables,
        builder: (context, state) => const RestaurantTablesScreen(),
      ),
      GoRoute(
        path: AppRoutes.receivingDocuments,
        builder: (context, state) => const ReceivingDocumentListScreen(),
      ),
      GoRoute(
        path: AppRoutes.receivingDocumentCreate,
        builder: (context, state) => const ReceivingDocumentFormScreen(),
      ),
      GoRoute(
        path: '${AppRoutes.receivingDocuments}/:documentId',
        builder: (context, state) => ReceivingDocumentDetailScreen(
          documentId: state.pathParameters['documentId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.receivingDocuments}/:documentId/edit',
        builder: (context, state) => ReceivingDocumentFormScreen(
          documentId: state.pathParameters['documentId'],
        ),
      ),
      GoRoute(
        path: '${AppRoutes.warehouseLocations}/:locationId',
        builder: (context, state) => WarehouseLocationDetailScreen(
          locationId: state.pathParameters['locationId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.warehouseLocations}/:locationId/edit',
        builder: (context, state) => WarehouseLocationFormScreen(
          locationId: state.pathParameters['locationId'],
        ),
      ),
      GoRoute(
        path: '${AppRoutes.warehouseZones}/:zoneId',
        builder: (context, state) => WarehouseZoneDetailScreen(
          zoneId: state.pathParameters['zoneId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.warehouseZones}/:zoneId/edit',
        builder: (context, state) =>
            WarehouseZoneFormScreen(zoneId: state.pathParameters['zoneId']),
      ),
      GoRoute(
        path: '${AppRoutes.warehouses}/:warehouseId',
        builder: (context, state) => WarehouseDetailScreen(
          warehouseId: state.pathParameters['warehouseId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.warehouses}/:warehouseId/edit',
        builder: (context, state) => WarehouseFormScreen(
          warehouseId: state.pathParameters['warehouseId'],
        ),
      ),
      GoRoute(
        path: AppRoutes.categoryCreate,
        builder: (context, state) => const CategoryFormScreen(),
      ),
      GoRoute(
        path: '${AppRoutes.categories}/:categoryId',
        builder: (context, state) => CategoryDetailScreen(
          categoryId: state.pathParameters['categoryId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.categories}/:categoryId/edit',
        builder: (context, state) =>
            CategoryFormScreen(categoryId: state.pathParameters['categoryId']),
      ),
      GoRoute(
        path: '${AppRoutes.products}/:productId',
        builder: (context, state) => ProductDetailScreen(
          productId: state.pathParameters['productId'] ?? '',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.products}/:productId/edit',
        builder: (context, state) =>
            ProductFormScreen(productId: state.pathParameters['productId']),
      ),
      GoRoute(
        path: '${AppRoutes.users}/:userId',
        builder: (context, state) =>
            UserDetailScreen(userId: state.pathParameters['userId'] ?? ''),
      ),
      GoRoute(
        path: '${AppRoutes.users}/:userId/edit',
        builder: (context, state) =>
            UserFormScreen(userId: state.pathParameters['userId']),
      ),
      GoRoute(
        path: '${AppRoutes.users}/:userId/reset-password',
        builder: (context, state) => ResetUserPasswordScreen(
          userId: state.pathParameters['userId'] ?? '',
        ),
      ),
      GoRoute(
        path: AppRoutes.audit,
        builder: (context, state) => const AuditListScreen(),
      ),
      GoRoute(
        path: AppRoutes.demo,
        builder: (context, state) => const DemoDashboardScreen(),
      ),
      GoRoute(
        path: AppRoutes.supportServices,
        builder: (context, state) => const SupportServicesScreen(),
      ),
      GoRoute(
        path: AppRoutes.supportLogin,
        builder: (context, state) => SupportLoginScreen(
          initialCategoryId: state.uri.queryParameters['categoryId'],
          initialEmail: state.uri.queryParameters['email'],
          emailVerified: state.uri.queryParameters['verified'] == 'true',
        ),
      ),
      GoRoute(
        path: AppRoutes.supportRegister,
        builder: (context, state) => SupportRegistrationScreen(
          initialCategoryId: state.uri.queryParameters['categoryId'],
        ),
      ),
      GoRoute(
        path: AppRoutes.supportPortal,
        builder: (context, state) => SupportPortalScreen(
          individualSession:
              state.uri.queryParameters['session'] == 'individual',
        ),
      ),
      GoRoute(
        path: AppRoutes.supportTicketCreate,
        builder: (context, state) => SupportTicketCreateScreen(
          individualSession:
              state.uri.queryParameters['session'] == 'individual',
          initialCategoryId: state.uri.queryParameters['categoryId'],
        ),
      ),
      GoRoute(
        path: AppRoutes.supportTeam,
        builder: (context, state) => const SupportTeamScreen(),
      ),
      GoRoute(
        path: AppRoutes.supportManagement,
        builder: (context, state) => const SupportManagementScreen(),
      ),
      GoRoute(
        path: AppRoutes.supportReports,
        builder: (context, state) => SupportReportsScreen(
          customerView: state.uri.queryParameters['customer'] == 'true',
          individualSession:
              state.uri.queryParameters['session'] == 'individual',
        ),
      ),
      GoRoute(
        path: '/support/tickets/:ticketId',
        builder: (context, state) => SupportTicketDetailScreen(
          ticketId: state.pathParameters['ticketId'] ?? '',
          staffView: state.uri.queryParameters['staff'] == 'true',
          individualSession:
              state.uri.queryParameters['session'] == 'individual',
        ),
      ),
      GoRoute(
        path: '${AppRoutes.audit}/:eventId',
        builder: (context, state) =>
            AuditDetailScreen(eventId: state.pathParameters['eventId'] ?? ''),
      ),
      GoRoute(
        path: AppRoutes.notFound,
        builder: (context, state) => const NotFoundScreen(),
      ),
    ],
  );
});
