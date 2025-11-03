import time
import expr
import stmt
from tokentype import TokenType
from errors import LoxRuntimeError, Return
from environment import Environment
from lox_callable import LoxCallable
from lox_function import LoxFunction
from lox_class import LoxClass
from lox_instance import LoxInstance
from lox_token import LoxToken

class Clock(LoxCallable):
    """A native Lox function 'clock()' that returns the time in seconds."""
    def arity(self) -> int:
        return 0
    
    def call(self, interpreter, arguments):
        return time.time()
        
    def __str__(self):
        return "<native fn>"

class Interpreter(expr.Visitor, stmt.Visitor):
    def __init__(self, error_reporter):
        self.error_reporter = error_reporter
        # globals holds references to global variables (like native functions)
        self.globals = Environment()
        # environment points to the *current* environment
        self.environment = self.globals
        # locals stores the resolved distances for variables
        self.locals = {}

        # Define native functions
        self.globals.define("clock", Clock())

    def interpret(self, statements: list[stmt.Stmt]):
        """Main entry point to interpret a list of statements."""
        try:
            for statement in statements:
                self.execute(statement)
        except LoxRuntimeError as e:
            self.error_reporter.runtime_error(e)

    # --- Statement Execution ---

    def visit_Expression_Stmt(self, stmt: stmt.Expression):
        self.evaluate(stmt.expression)
        return None

    def visit_Block_Stmt(self, stmt: stmt.Block):
        self.execute_block(stmt.statements, Environment(self.environment))
        return None

    def visit_Class_Stmt(self, stmt: stmt.Class):
        superclass = None
        if stmt.superclass:
            superclass = self.evaluate(stmt.superclass)
            if not isinstance(superclass, LoxClass):
                raise LoxRuntimeError(stmt.superclass.name, "Superclass must be a class.")

        self.environment.define(stmt.name.lexeme, None)
        
        if stmt.superclass:
            self.environment = Environment(self.environment)
            self.environment.define("super", superclass)
            
        methods = {}
        for method in stmt.methods:
            is_initializer = method.name.lexeme == "init"
            function = LoxFunction(method, self.environment, is_initializer)
            methods[method.name.lexeme] = function
            
        klass = LoxClass(stmt.name.lexeme, superclass, methods)
        
        if superclass:
            self.environment = self.environment.enclosing
            
        self.environment.assign(stmt.name, klass)
        return None

    def visit_If_Stmt(self, stmt: stmt.If):
        if self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)
        return None

    def visit_Print_Stmt(self, stmt: stmt.Print):
        value = self.evaluate(stmt.expression)
        print(self.stringify(value))
        return None

    def visit_Return_Stmt(self, stmt: stmt.Return):
        value = None
        if stmt.value is not None:
            value = self.evaluate(stmt.value)
        # We use an exception to unwind the stack
        raise Return(value)

    def visit_Var_Stmt(self, stmt: stmt.Var):
        value = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        
        self.environment.define(stmt.name.lexeme, value)
        return None

    def visit_While_Stmt(self, stmt: stmt.While):
        while self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.body)
        return None

    def visit_Function_Stmt(self, stmt: stmt.Function):
        # We pass self.environment, which is the *current* environment
        # when the function is *defined*. This creates the closure.
        function = LoxFunction(stmt, self.environment, is_initializer=False)
        self.environment.define(stmt.name.lexeme, function)
        return None

    # --- Expression Evaluation ---

    def visit_Assign_Expr(self, expr: expr.Assign):
        value = self.evaluate(expr.value)
        
        distance = self.locals.get(expr)
        if distance is not None:
            self.environment.assign_at(distance, expr.name, value)
        else:
            self.globals.assign(expr.name, value)
            
        return value

    def visit_Logical_Expr(self, expr: expr.Logical):
        left = self.evaluate(expr.left)
        
        if expr.operator.type == TokenType.OR:
            # Short-circuit
            if self.is_truthy(left): return left
        else: # AND
            # Short-circuit
            if not self.is_truthy(left): return left
            
        return self.evaluate(expr.right)

    def visit_Binary_Expr(self, expr: expr.Binary):
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)
        
        op = expr.operator.type
        
        # Arithmetic
        if op == TokenType.MINUS:
            self.check_number_operands(expr.operator, left, right)
            return float(left) - float(right)
        if op == TokenType.SLASH:
            self.check_number_operands(expr.operator, left, right)
            if right == 0:
                raise LoxRuntimeError(expr.operator, "Division by zero.")
            return float(left) / float(right)
        if op == TokenType.STAR:
            self.check_number_operands(expr.operator, left, right)
            return float(left) * float(right)
        if op == TokenType.PLUS:
            if isinstance(left, float) and isinstance(right, float):
                return float(left) + float(right)
            if isinstance(left, str) and isinstance(right, str):
                return str(left) + str(right)
            # Allow "string" + 1.0 -> "string1.0"
            if (isinstance(left, str) and isinstance(right, (float, int))) or \
               (isinstance(left, (float, int)) and isinstance(right, str)):
                return self.stringify(left) + self.stringify(right)

            raise LoxRuntimeError(expr.operator, "Operands must be two numbers or two strings.")
            
        # Comparison
        if op == TokenType.GREATER:
            self.check_number_operands(expr.operator, left, right)
            return float(left) > float(right)
        if op == TokenType.GREATER_EQUAL:
            self.check_number_operands(expr.operator, left, right)
            return float(left) >= float(right)
        if op == TokenType.LESS:
            self.check_number_operands(expr.operator, left, right)
            return float(left) < float(right)
        if op == TokenType.LESS_EQUAL:
            self.check_number_operands(expr.operator, left, right)
            return float(left) <= float(right)
            
        # Equality
        if op == TokenType.BANG_EQUAL: return not self.is_equal(left, right)
        if op == TokenType.EQUAL_EQUAL: return self.is_equal(left, right)
        
        # Unreachable
        return None

    def visit_Call_Expr(self, expr: expr.Call):
        callee = self.evaluate(expr.callee)
        
        arguments = []
        for arg in expr.arguments:
            arguments.append(self.evaluate(arg))
            
        if not isinstance(callee, LoxCallable):
            raise LoxRuntimeError(expr.paren, "Can only call functions and classes.")
            
        if len(arguments) != callee.arity():
            raise LoxRuntimeError(expr.paren, f"Expected {callee.arity()} arguments but got {len(arguments)}.")
            
        return callee.call(self, arguments)

    def visit_Get_Expr(self, expr: expr.Get):
        object = self.evaluate(expr.object)
        if isinstance(object, LoxInstance):
            return object.get(expr.name)
        
        raise LoxRuntimeError(expr.name, "Only instances have properties.")

    def visit_Set_Expr(self, expr: expr.Set):
        object = self.evaluate(expr.object)
        
        if not isinstance(object, LoxInstance):
            raise LoxRuntimeError(expr.name, "Only instances have fields.")
            
        value = self.evaluate(expr.value)
        object.set(expr.name, value)
        return value

    def visit_Super_Expr(self, expr: expr.Super):
        distance = self.locals.get(expr)
        superclass = self.environment.get_at(distance, "super")
        
        # 'this' is always in the environment *inside* 'super's
        object = self.environment.get_at(distance - 1, "this")
        
        method = superclass.find_method(expr.method.lexeme)
        
        if method is None:
            raise LoxRuntimeError(expr.method, f"Undefined property '{expr.method.lexeme}'.")
            
        return method.bind(object)

    def visit_This_Expr(self, expr: expr.This):
        return self.look_up_variable(expr.keyword, expr)

    def visit_Grouping_Expr(self, expr: expr.Grouping):
        return self.evaluate(expr.expression)

    def visit_Literal_Expr(self, expr: expr.Literal):
        return expr.value

    def visit_Unary_Expr(self, expr: expr.Unary):
        right = self.evaluate(expr.right)
        
        op = expr.operator.type
        if op == TokenType.MINUS:
            self.check_number_operand(expr.operator, right)
            return -float(right)
        if op == TokenType.BANG:
            return not self.is_truthy(right)
            
        # Unreachable
        return None

    def visit_Variable_Expr(self, expr: expr.Variable):
        return self.look_up_variable(expr.name, expr)

    # --- Resolver Helper ---

    def resolve(self, expr: expr.Expr, depth: int):
        """Called by the Resolver to tell the interpreter how far
        to look up a variable.
        """
        self.locals[expr] = depth

    # --- Core Helpers ---

    def look_up_variable(self, name: LoxToken, expr: expr.Expr):
        distance = self.locals.get(expr)
        if distance is not None:
            # It's a resolved local variable
            return self.environment.get_at(distance, name.lexeme)
        else:
            # It's a global variable
            return self.globals.get(name)

    def execute_block(self, statements: list[stmt.Stmt], environment: Environment):
        """Executes a block of statements in a new, given environment."""
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            # Restore the previous environment
            self.environment = previous

    def execute(self, stmt: stmt.Stmt):
        """Executes a single statement."""
        stmt.accept(self)

    def evaluate(self, expr: expr.Expr) -> object:
        """Evaluates a single expression."""
        return expr.accept(self)

    # --- Truthiness and Equality ---

    def is_truthy(self, obj: object) -> bool:
        """Lox's rule for truthiness: 'nil' and 'false' are falsey,
        everything else is truthy.
        """
        if obj is None: return False
        if isinstance(obj, bool): return obj
        return True

    def is_equal(self, a: object, b: object) -> bool:
        """Lox's rule for equality."""
        if a is None and b is None: return True
        if a is None: return False
        return a == b

    # --- Type Checking ---

    def check_number_operand(self, operator: LoxToken, operand: object):
        if isinstance(operand, (float, int)):
            return
        raise LoxRuntimeError(operator, "Operand must be a number.")

    def check_number_operands(self, operator: LoxToken, left: object, right: object):
        if isinstance(left, (float, int)) and isinstance(right, (float, int)):
            return
        raise LoxRuntimeError(operator, "Operands must be numbers.")

    # --- Stringification ---

    def stringify(self, obj: object) -> str:
        """Convert a Lox value to a Python string for printing."""
        if obj is None: return "nil"
        
        if isinstance(obj, float):
            text = str(obj)
            if text.endswith(".0"):
                return text[:-2]
            return text
            
        if isinstance(obj, bool):
            return "true" if obj else "false"
            
        return str(obj)