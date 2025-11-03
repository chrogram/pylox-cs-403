from lox_callable import LoxCallable
from lox_instance import LoxInstance
from lox_function import LoxFunction
from typing import List, Dict

class LoxClass(LoxCallable):
    def __init__(self, name: str, superclass, methods: Dict[str, LoxFunction]):
        self.name = name
        self.superclass = superclass
        self.methods = methods

    def arity(self) -> int:
        """Returns the arity of the initializer (constructor)."""
        initializer = self.find_method("init")
        return initializer.arity() if initializer else 0

    def call(self, interpreter, arguments: List[object]) -> object:
        """Creates a new instance of the class."""
        instance = LoxInstance(self)
        
        initializer = self.find_method("init")
        if initializer:
            initializer.bind(instance).call(interpreter, arguments)
            
        return instance
    
    def find_method(self, name: str) -> LoxFunction:
        """Finds a method in this class or its superclasses."""
        if name in self.methods:
            return self.methods[name]
        
        if self.superclass is not None:
            return self.superclass.find_method(name)
        
        return None

    def __str__(self):
        return self.name