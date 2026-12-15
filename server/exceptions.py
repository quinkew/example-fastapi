class ServiceError(Exception):
    """Метаклассс для переопределения последующими exceptions"""
    status_code = 500
    detail = 'Internal error'

    def __init__(self, detail: str | None = None):
       self.detail = detail or self.detail 

class PostNotFound(ServiceError):
    status_code = 404
    detail = 'Post not found'

class UserNotFound(ServiceError):
    status_code = 404
    detail = 'User not found'

class VoteNotFound(ServiceError):
    status_code = 404
    detail = 'Vote not found'

class NotAuthorizedUser(ServiceError):
    status_code = 403
    detail = 'Not Authorized to perform that action'

class InvalidCredentials(ServiceError):
    status_code = 403
    detail = 'Wrong inload credentials'

class AlreadyVoted(ServiceError):
    status_code = 409
    detail = 'Alredy voted by user'