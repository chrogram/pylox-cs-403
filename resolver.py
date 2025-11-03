import expr
import stmt
from typing import List, Dict, Deque
from collections import deque
from enum import Enum, auto

class FunctionType(Enum):
    NONE = auto()
    FUNCTION = auto()
    INITIALIZER = auto()
    METHOD = auto()
    
class ClassType(Enum):
    NONE = auto()
    CLASS = auto()
    SUBCLASS = auto()

class Resolver(expr.Visitor, stmt.Visitor):
    def __init__(self, interpreter, error_reporter):
        self.interpreter = interpreter
        self.scopes: Deque[Dict[str, bool]] = deque()
        self.error_reporter = error_reporter
        self.current_function = FunctionType.NONE
        self.current_class = ClassType.NONE

    # --- Statement Visitor Methods ---

    def visit_Block_Stmt(self, stmt: stmt.Block):
        self.begin_scope()
        self.resolve_statements(stmt.statements)
        self.end_scope()
        return None

    def visit_Class_Stmt(self, stmt: stmt.Class):
        enclosing_class = self.current_class
        self.current_class = ClassType.CLASS
        
        self.declare(stmt.name)
        self.define(stmt.name)
        
        if stmt.superclass and stmt.name.lexeme == stmt.superclass.name.lexeme:
            self.error_reporter.error(stmt.superclass.name, "A class can't inherit from itself.")
            
        if stmt.superclass:
            self.current_class = ClassType.SUBCLASS
            self.resolve_expression(stmt.superclass)
            
        if stmt.superclass:
            self.begin_scope()
            self.scopes[-1]["super"] = True
            
        self.begin_scope()
        self.scopes[-1]["this"] = True
        
        for method in stmt.methods:
            declaration = FunctionType.METHOD
            if method.name.lexeme == "init":
                declaration = FunctionType.INITIALIZER
            self.resolve_function(method, declaration)
            
        self.end_scope()
        
        if stmt.superclass:
            self.end_scope()
            
        self.current_class = enclosing_class
        return None

    def visit_Expression_Stmt(self, stmt: stmt.Expression):
        self.resolve_expression(stmt.expression)
        return None

    def visit_Function_Stmt(self, stmt: stmt.Function):
        self.declare(stmt.name)
        self.define(stmt.name)
        self.resolve_function(stmt, FunctionType.FUNCTION)
        return None

    def visit_If_Stmt(self, stmt: stmt.If):
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.then_branch)
        if stmt.else_branch:
            self.resolve_statement(stmt.else_branch)
        return None

    def visit_Print_Stmt(self, stmt: stmt.Print):
        self.resolve_expression(stmt.expression)
        return None

    def visit_Return_Stmt(self, stmt: stmt.Return):
        if self.current_function == FunctionType.NONE:
            self.error_reporter.error(stmt.keyword, "Can't return from top-level code.")
        
        if stmt.value:
            if self.current_function == FunctionType.INITIALIZER:
                self.error_reporter.error(stmt.keyword, "Can't return a value from an initializer.")
            self.resolve_expression(stmt.value)
        return None

    def visit_Var_Stmt(self, stmt: stmt.Var):
        self.declare(stmt.name)
        if stmt.initializer:
            self.resolve_expression(stmt.initializer)
        self.define(stmt.name)
        return None

    def visit_While_Stmt(self, stmt: stmt.While):
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.body)
        return None

    # --- Expression Visitor Methods ---

    def visit_Assign_Expr(self, expr: expr.Assign):
        self.resolve_expression(expr.value)
        self.resolve_local(expr, expr.name)
        return None

    def visit_Binary_Expr(self, expr: expr.Binary):
        self.resolve_expression(expr.left)
        self.resolve_expression(expr.right)
        return None

    def visit_Call_Expr(self, expr: expr.Call):
        self.resolve_expression(expr.callee)
        for argument in expr.arguments:
            self.resolve_expression(argument)
        return None

    def visit_Get_Expr(self, expr: expr.Get):
        self.resolve_expression(expr.object)
        return None

    def visit_Grouping_Expr(self, expr: expr.Grouping):
        self.resolve_expression(expr.expression)
        return None

    def visit_Literal_Expr(self, expr: expr.Literal):
        return None

    def visit_Logical_Expr(self, expr: expr.Logical):
        self.resolve_expression(expr.left)
        self.resolve_expression(expr.right)
        return None

    def visit_Set_Expr(self, expr: expr.Set):
        self.resolve_expression(expr.value)
        self.resolve_expression(expr.object)
        return None

    def visit_Super_Expr(self, expr: expr.Super):
        if self.current_class == ClassType.NONE:
            self.error_reporter.error(expr.keyword, "Can't use 'super' outside of a class.")
        elif self.current_class != ClassType.SUBCLASS:
            self.error_reporter.error(expr.keyword, "Can't use 'super' in a class with no superclass.")
            
        self.resolve_local(expr, expr.keyword)
        return None

    def visit_This_Expr(self, expr: expr.This):
        if self.current_class == ClassType.NONE:
            self.error_reporter.error(expr.keyword, "Can't use 'this' outside of a class.")
            return None
            
        self.resolve_local(expr, expr.keyword)
        return None

    def visit_Unary_Expr(self, expr: expr.Unary):
        self.resolve_expression(expr.right)
        return None

    def visit_Variable_Expr(self, expr: expr.Variable):
        if self.scopes and self.scopes[-1].get(expr.name.lexeme) is False:
            self.error_reporter.error(expr.name, "Can't read local variable in its own initializer.")
        
        self.resolve_local(expr, expr.name)
        return None

    # --- Public API ---

    def resolve_statements(self, statements: List[stmt.Stmt]):
        """Public entry point for resolving a list of statements."""
        for statement in statements:
            self.resolve_statement(statement)

    # --- Helper Methods ---

    def resolve_statement(self, statement: stmt.Stmt):
        statement.accept(self)

    def resolve_expression(self, expression: expr.Expr):
        expression.accept(self)

    def resolve_function(self, function: stmt.Function, type: FunctionType):
        enclosing_function = self.current_function
        self.current_function = type
        
        self.begin_scope()
        for param in function.params:
            self.declare(param)
            self.define(param)
        self.resolve_statements(function.body)
        self.end_scope()
        
        self.current_function = enclosing_function

    def begin_scope(self):
        self.scopes.append({})

    def end_scope(self):
        self.scopes.pop()

    def declare(self, name):
        if not self.scopes:
            return
        scope = self.scopes[-1]
        if name.lexeme in scope:
            self.error_reporter.error(name, "Already a variable with this name in this scope.")
        scope[name.lexeme] = False # False means "declared but not yet defined"

    def define(self, name):
        if not self.scopes:
            return
        self.scopes[-1][name.lexeme] = True # True means "defined and available"

    def resolve_local(self, expression, name):
        """Find the scope where the variable is defined and tell the interpreter."""
        for i, scope in enumerate(reversed(self.scopes)):
            if name.lexeme in scope:
                # Calculate distance and resolve
                distance = i
                self.interpreter.resolve(expression, distance)
                return
        
        # If not found, assume it's global (which we don't resolve)