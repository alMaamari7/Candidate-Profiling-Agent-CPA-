class AuthError(Exception):
    def __init__(self, message: str)-> None:
        super().__init__(message)
        self.message = message


class EmailAlreadyExistsError(AuthError):
    """Email already registered"""
    def __init__(self, message: str = "Email already exists.") -> None:
        super().__init__(message)




class InvalidCredentialsError(AuthError):
    """Email not found or password wrong."""
    def __init__(self, message: str = "Invalid email or password.") -> None:
        super().__init__(message)