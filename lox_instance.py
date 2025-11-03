from errors import LoxRuntimeError
from lox_token import LoxToken

# Forward declare LoxClass to avoid circular import
class LoxClass:
    pass

class LoxInstance:
    def __init__(self, klass: LoxClass):
        self.klass = klass
        self.fields = {}

    def get(self, name: LoxToken):
        """Get a property (field or method)."""
        if name.lexeme in self.fields:
            return self.fields[name.lexeme]
        
        method = self.klass.find_method(name.lexeme)
        if method is not None:
            return method.bind(self)

        raise LoxRuntimeError(name, f"Undefined property '{name.lexeme}'.")

    def set(self, name: LoxToken, value: object):
        """Set a field on the instance."""
        self.fields[name.lexeme] = value

    def __str__(self):
        return f"{self.klass.name} instance"