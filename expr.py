from abc import ABC, abstractmethod
from lox_token import LoxToken
from typing import List

class Expr(ABC):
    @abstractmethod
    def accept(self, visitor):
        pass

class Visitor(ABC):
    @abstractmethod
    def visit_Assign_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Binary_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Call_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Get_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Grouping_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Literal_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Logical_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Set_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Super_Expr(self, expr):
        pass

    @abstractmethod
    def visit_This_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Unary_Expr(self, expr):
        pass

    @abstractmethod
    def visit_Variable_Expr(self, expr):
        pass

class Assign(Expr):
    def __init__(self, name: LoxToken, value: Expr):
        self.name = name
        self.value = value

    def accept(self, visitor):
        return visitor.visit_Assign_Expr(self)

class Binary(Expr):
    def __init__(self, left: Expr, operator: LoxToken, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept(self, visitor):
        return visitor.visit_Binary_Expr(self)

class Call(Expr):
    def __init__(self, callee: Expr, paren: LoxToken, arguments: List[Expr]):
        self.callee = callee
        self.paren = paren
        self.arguments = arguments

    def accept(self, visitor):
        return visitor.visit_Call_Expr(self)

class Get(Expr):
    def __init__(self, object: Expr, name: LoxToken):
        self.object = object
        self.name = name

    def accept(self, visitor):
        return visitor.visit_Get_Expr(self)

class Grouping(Expr):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor):
        return visitor.visit_Grouping_Expr(self)

class Literal(Expr):
    def __init__(self, value: object):
        self.value = value

    def accept(self, visitor):
        return visitor.visit_Literal_Expr(self)

class Logical(Expr):
    def __init__(self, left: Expr, operator: LoxToken, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept(self, visitor):
        return visitor.visit_Logical_Expr(self)

class Set(Expr):
    def __init__(self, object: Expr, name: LoxToken, value: Expr):
        self.object = object
        self.name = name
        self.value = value

    def accept(self, visitor):
        return visitor.visit_Set_Expr(self)

class Super(Expr):
    def __init__(self, keyword: LoxToken, method: LoxToken):
        self.keyword = keyword
        self.method = method

    def accept(self, visitor):
        return visitor.visit_Super_Expr(self)

class This(Expr):
    def __init__(self, keyword: LoxToken):
        self.keyword = keyword

    def accept(self, visitor):
        return visitor.visit_This_Expr(self)

class Unary(Expr):
    def __init__(self, operator: LoxToken, right: Expr):
        self.operator = operator
        self.right = right

    def accept(self, visitor):
        return visitor.visit_Unary_Expr(self)

class Variable(Expr):
    def __init__(self, name: LoxToken):
        self.name = name

    def accept(self, visitor):
        return visitor.visit_Variable_Expr(self)