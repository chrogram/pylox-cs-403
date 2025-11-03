from lox_callable import LoxCallable
from environment import Environment
from stmt import Function
from errors import Return
from typing import List

class LoxFunction(LoxCallable):
    def __init__(self, declaration: Function, closure: Environment, is_initializer: bool):
        self.declaration = declaration
        self.closure = closure
        self.is_initializer = is_initializer

    def arity(self) -> int:
        return len(self.declaration.params)

    def call(self, interpreter, arguments: List[object]) -> object:
        # Create a new environment for the function's scope,
        # enclosing the function's closure.
        environment = Environment(self.closure)
        
        # Bind arguments to parameters
        for i in range(len(self.declaration.params)):
            environment.define(self.declaration.params[i].lexeme, arguments[i])

        try:
            # Execute the function body
            interpreter.execute_block(self.declaration.body, environment)
        except Return as return_value:
            # Handle 'return' statement
            if self.is_initializer:
                return self.closure.get_at(0, "this")
            return return_value.value
        
        # If it's an initializer, implicitly return 'this'
        if self.is_initializer:
            return self.closure.get_at(0, "this")
        
        # Implicit return null
        return None

    def bind(self, instance):
        """Binds 'this' to an instance, creating a method."""
        environment = Environment(self.closure)
        environment.define("this", instance)
        return LoxFunction(self.declaration, environment, self.is_initializer)

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"