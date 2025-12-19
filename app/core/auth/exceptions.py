class AuthError(Exception):
    pass


class MissingAuthorizationError(AuthError):
    pass


class InvalidTokenError(AuthError):
    pass
