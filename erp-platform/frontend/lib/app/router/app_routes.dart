class AppRoutes {
  const AppRoutes._();

  static const splash = '/';
  static const login = '/login';
  static const forgotPassword = '/login/forgot-password';
  static const mfaVerify = '/login/mfa';
  static const dashboard = '/dashboard';
  static const companies = '/companies';
  static const companyCreate = '/companies/new';
  static const currentCompany = '/companies/current';
  static const users = '/users';
  static const userCreate = '/users/new';
  static const currentUser = '/users/me';
  static const changeMyPassword = '/users/me/change-password';
  static const mfaSettings = '/users/me/mfa';
  static const products = '/products';
  static const productCreate = '/products/new';
  static const categories = '/categories';
  static const categoryCreate = '/categories/new';
  static const inventory = '/inventory';
  static const warehouses = '/warehouses';
  static const warehouseCreate = '/warehouses/new';
  static const warehouseZones = '/warehouse-zones';
  static const warehouseZoneCreate = '/warehouse-zones/new';
  static const warehouseLocations = '/warehouse-locations';
  static const warehouseLocationCreate = '/warehouse-locations/new';
  static const receivingDocuments = '/receiving-documents';
  static const receivingDocumentCreate = '/receiving-documents/new';
  static const restaurantTables = '/restaurant/tables';
  static const restaurantSectors = '/restaurant/sectors';
  static const restaurantStaff = '/restaurant/staff';
  static const restaurantMenuAvailability = '/restaurant/menu-availability';
  static const restaurantTableQrCodes = '/restaurant/table-qr-codes';
  static const restaurantOnlineMenu = '/restaurant/online-menu';
  static String restaurantOnlineMenuPreview(String qrCode) => Uri(
    path: restaurantOnlineMenu,
    queryParameters: {'qr_code': qrCode},
  ).toString();
  static const restaurantSectorCreate = '/restaurant/sectors/new';
  static String restaurantSectorEdit(String sectorId) =>
      '/restaurant/sectors/$sectorId/edit';
  static const audit = '/audit';
  static const demo = '/demo';
  static const supportLogin = '/support/login';
  static const supportPortal = '/support/portal';
  static const supportTicketCreate = '/support/tickets/new';
  static const supportTeam = '/support/team';
  static const supportManagement = '/support/management';
  static const supportReports = '/support/reports';
  static String get supportIndividualPortal => Uri(
    path: supportPortal,
    queryParameters: {'session': 'individual'},
  ).toString();
  static String supportCreateTicket({bool individual = false}) => Uri(
    path: supportTicketCreate,
    queryParameters: individual ? {'session': 'individual'} : null,
  ).toString();
  static String supportReport({
    bool customer = false,
    bool individual = false,
  }) => Uri(
    path: supportReports,
    queryParameters:
        {
          if (customer) 'customer': 'true',
          if (individual) 'session': 'individual',
        }.isEmpty
        ? null
        : {
            if (customer) 'customer': 'true',
            if (individual) 'session': 'individual',
          },
  ).toString();
  static String supportTicket(
    String ticketId, {
    bool staff = false,
    bool individual = false,
  }) => Uri(
    path: '/support/tickets/$ticketId',
    queryParameters:
        {
          if (staff) 'staff': 'true',
          if (individual) 'session': 'individual',
        }.isEmpty
        ? null
        : {if (staff) 'staff': 'true', if (individual) 'session': 'individual'},
  ).toString();
  static const notFound = '/not-found';
}
