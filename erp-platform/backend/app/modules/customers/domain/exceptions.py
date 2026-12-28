class CustomerError(Exception):
    pass


class CustomerNotFoundError(CustomerError):
    pass


class CustomerDocumentAlreadyExistsError(CustomerError):
    pass


class CustomerInvalidDataError(CustomerError):
    pass
