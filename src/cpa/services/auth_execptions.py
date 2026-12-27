class AuthError(Exception):
    



    def __init__(self, message: str)-> None:
        super().__init__(message)
        self.message = message


class EmailAlreadyExistsError(AuthError):
    """Email already registered"""
  



class PasswordsDoNotMatchError(AuthError):
    """Passwords do not match."""
