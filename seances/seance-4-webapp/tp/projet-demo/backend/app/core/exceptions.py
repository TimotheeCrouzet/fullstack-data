class BusinessError(Exception):
    pass


class NotFoundError(BusinessError):
    pass


class ConflictError(BusinessError):
    pass


class EmailAlreadyUsedError(ConflictError):
    pass


class ForbiddenError(BusinessError):
    pass
