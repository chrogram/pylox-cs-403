from abc import ABC, abstractmethod
from lox_token import LoxToken
from expr import Expr
from typing import List

class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor):
        pass

class Visitor(ABC):
    @abstractmethod
    def visit_Block_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Class_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Expression_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Function_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_If_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Print_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Return_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_Var_Stmt(self, stmt):
        pass

    @abstractmethod
    def visit_While_Stmt(self, stmt):
        pass

class Block(Stmt):
    def __init__(self, statements: List[Stmt]):
        self.statements = statements

    def accept(self, visitor):
        return visitor.visit_Block_Stmt(self)

class Class(Stmt):
    def __init__(self, name: LoxToken, superclass: Expr, methods: List[Stmt]):
        self.name = name
        self.superclass = superclass
        self.methods = methods

    def accept(self, visitor):
        return visitor.visit_Class_Stmt(self)

class Expression(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor):
        return visitor.visit_Expression_Stmt(self)

class Function(Stmt):
    def __init__(self, name: LoxToken, params: List[LoxToken], body: List[Stmt]):
        self.name = name
        self.params = params
        self.body = body

    def accept(self, visitor):
        return visitor.visit_Function_Stmt(self)

class If(Stmt):
    def __init__(self, condition: Expr, then_branch: Stmt, else_branch: Stmt):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

    def accept(self, visitor):
        return visitor.visit_If_Stmt(self)

class Print(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor):
        return visitor.visit_Print_Stmt(self)

class Return(Stmt):
    def __init__(self, keyword: LoxToken, value: Expr):
        self.keyword = keyword
        self.value = value

    def accept(self, visitor):
        return visitor.visit_Return_Stmt(self)

class Var(Stmt):
    def __init__(self, name: LoxToken, initializer: Expr):
        self.name = name
        self.initializer = initializer

    def accept(self, visitor):
        return visitor.visit_Var_Stmt(self)

class While(Stmt):
    def __init__(self, condition: Expr, body: Stmt):
        self.condition = condition
        self.body = body

    def accept(self, visitor):
        return visitor.visit_While_Stmt(self)