from lox_token import LoxToken

class LoxRuntimeError(Exception):
    """Custom exception for Lox runtime errors."""
    def __init__(self, token: LoxToken, message: str):
        super().__init__(message)
        self.token = token
        self.message = message

class Return(Exception):
    """
    A 'hacky' exception used to unwind the stack for a return statement.
    It's not a 'real' error, just a control-flow mechanism.
    """
    def __init__(self, value: object):
        super().__init__()
        self.value = value