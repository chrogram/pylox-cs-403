from lox_token import LoxToken
from errors import LoxRuntimeError

class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing
    
    #Define a new variable in the current scope.
    def define(self, name: str, value: object):
        self.values[name] = value

    # Get a variable's value, checking current and enclosing scopes.
    def get(self, name: LoxToken) -> object:
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        
        if self.enclosing is not None:
            return self.enclosing.get(name)
        
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    # Assign a new value to an *existing* variable.
    def assign(self, name: LoxToken, value: object):
        
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return
        
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
    
    # Get a variable from a specific enclosing scope.
    def get_at(self, distance: int, name: str) -> object:
        return self.ancestor(distance).values.get(name)

    # Assign a variable in a specific enclosing scope.
    def assign_at(self, distance: int, name: LoxToken, value: object):
        self.ancestor(distance).values[name.lexeme] = value

    # Get the environment at a specific distance.
    def ancestor(self, distance: int):
        environment = self
        for _ in range(distance):
            environment = environment.enclosing
        return environment