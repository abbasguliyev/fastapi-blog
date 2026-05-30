from fastapi import HTTPException, status

class BlogNotFoundException(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND, 
            detail = "Blog Not Found", 
            headers = headers
        )

class BlogUnauthorizedException(HTTPException):
    def __init__(self, headers = None):
        super().__init__(
            status_code = status.HTTP_401_UNAUTHORIZED, 
            detail = "First login please!!!", 
            headers = headers
        )