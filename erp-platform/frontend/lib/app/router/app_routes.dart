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
  static const crm = '/crm';
  static const crmLeads = '/crm/leads';
  static const crmPipelines = '/crm/pipelines';
  static const crmOpportunities = '/crm/opportunities';
  static const crmActivities = '/crm/activities';
  static const crmInbox = '/crm/inbox';
  static const crmQuickReplies = '/crm/quick-replies';
  static const crmChannels = '/crm/channels';
  static const crmReports = '/crm/reports';
  static const crmSettings = '/crm/settings';
  static const supportServices = '/support/services';
  static const supportLogin = '/support/login';
  static const supportRegister = '/support/register';
  static const supportPortal = '/support/portal';
  static const supportTicketCreate = '/support/tickets/new';
  static const supportTeam = '/support/team';
  static const supportManagement = '/support/management';
  static const supportReports = '/support/reports';
  static String get supportIndividualPortal => Uri(
    path: supportPortal,
    queryParameters: {'session': 'individual'},
  ).toString();
  static String supportLoginDestination({
    String? categoryId,
    String? email,
    bool verified = false,
  }) {
    final queryParameters = <String, String>{
      'categoryId': ?categoryId,
      'email': ?email,
      if (verified) 'verified': 'true',
    };
    return Uri(
      path: supportLogin,
      queryParameters: queryParameters.isEmpty ? null : queryParameters,
    ).toString();
  }

  static String supportRegisterDestination({String? categoryId}) {
    final queryParameters = <String, String>{'categoryId': ?categoryId};
    return Uri(
      path: supportRegister,
      queryParameters: queryParameters.isEmpty ? null : queryParameters,
    ).toString();
  }

  static String supportCreateTicket({
    bool individual = false,
    String? categoryId,
  }) {
    final queryParameters = <String, String>{
      if (individual) 'session': 'individual',
      'categoryId': ?categoryId,
    };
    return Uri(
      path: supportTicketCreate,
      queryParameters: queryParameters.isEmpty ? null : queryParameters,
    ).toString();
  }

  static String supportReport({
    bool customer = false,
    bool individual = false,
  }) {
    final queryParameters = <String, String>{
      if (customer) 'customer': 'true',
      if (individual) 'session': 'individual',
    };
    return Uri(
      path: supportReports,
      queryParameters: queryParameters.isEmpty ? null : queryParameters,
    ).toString();
  }

  static String supportTicket(
    String ticketId, {
    bool staff = false,
    bool individual = false,
  }) {
    final queryParameters = <String, String>{
      if (staff) 'staff': 'true',
      if (individual) 'session': 'individual',
    };
    return Uri(
      path: '/support/tickets/$ticketId',
      queryParameters: queryParameters.isEmpty ? null : queryParameters,
    ).toString();
  }

  static const notFound = '/not-found';
}
