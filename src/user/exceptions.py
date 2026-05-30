from fastapi import HTTPException, status

class UserNotFoundException(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND, 
            detail = "User not found", 
            headers = headers
        )

class UserAlredyExistsException(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST, 
            detail = "User alredy exists", 
            headers = headers
        )

class InvalidCredentials(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_401_UNAUTHORIZED, 
            detail = "Invalid credentials, check again please", 
            headers = headers
        )

class BadRequest(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST, 
            detail = "Something went wrong...", 
            headers = headers
        )

class ForbiddenException(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_403_FORBIDDEN, 
            detail = "You don't have permission for this operation!", 
            headers = headers
        )
