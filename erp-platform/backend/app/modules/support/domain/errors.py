from fastapi import HTTPException

ERROR_CODE_BY_STATUS = {
    401: "AUTH_TOKEN_INVALID",
    403: "AUTH_FORBIDDEN",
    404: "SUPPORT_RESOURCE_NOT_FOUND",
    409: "SUPPORT_CONFLICT",
    413: "SUPPORT_ATTACHMENT_TOO_LARGE",
    415: "SUPPORT_ATTACHMENT_TYPE_INVALID",
    422: "VALIDATION_ERROR",
    503: "SUPPORT_SERVICE_UNAVAILABLE",
}


class SupportHTTPException(HTTPException):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = ERROR_CODE_BY_STATUS.get(status_code, "INTERNAL_SERVER_ERROR")
