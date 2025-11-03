from lox_token import LoxToken
from errors import LoxRuntimeError

class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name: str, value: object):
        """Define a new variable in the current scope."""
        self.values[name] = value

    def get(self, name: LoxToken) -> object:
        """Get a variable's value, checking current and enclosing scopes."""
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        
        if self.enclosing is not None:
            return self.enclosing.get(name)
        
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    def assign(self, name: LoxToken, value: object):
        """Assign a new value to an *existing* variable."""
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return
        
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
    
    def get_at(self, distance: int, name: str) -> object:
        """Get a variable from a specific enclosing scope."""
        return self.ancestor(distance).values.get(name)

    def assign_at(self, distance: int, name: LoxToken, value: object):
        """Assign a variable in a specific enclosing scope."""
        self.ancestor(distance).values[name.lexeme] = value

    def ancestor(self, distance: int):
        """Get the environment at a specific distance."""
        environment = self
        for _ in range(distance):
            environment = environment.enclosing
        return environment