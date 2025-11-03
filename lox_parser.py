from tokentype import TokenType
from lox_token import LoxToken
from typing import List
import expr
import stmt

class ParseError(Exception):
    pass

class LoxParser:
    def __init__(self, tokens: List[LoxToken], error_reporter):
        self.tokens = tokens
        self.current = 0
        self.error_reporter = error_reporter
        self.had_error = False

    def parse(self) -> List[stmt.Stmt]:
        """Main entry point. Parses a list of statements."""
        statements = []
        while not self.is_at_end():
            statements.append(self.declaration())
        return statements

    # --- Grammar Rules ---

    def declaration(self) -> stmt.Stmt:
        try:
            if self.match(TokenType.CLASS): return self.class_declaration()
            if self.match(TokenType.FUN): return self.function("function")
            if self.match(TokenType.VAR): return self.var_declaration()
            return self.statement()
        except ParseError:
            self.synchronize()
            return None

    def class_declaration(self) -> stmt.Class:
        name = self.consume(TokenType.IDENTIFIER, "Expect class name.")
        
        superclass = None
        if self.match(TokenType.LESS):
            self.consume(TokenType.IDENTIFIER, "Expect superclass name.")
            superclass = expr.Variable(self.previous())
        
        self.consume(TokenType.LEFT_BRACE, "Expect '{' before class body.")
        
        methods = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            methods.append(self.function("method"))
            
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after class body.")
        return stmt.Class(name, superclass, methods)

    def function(self, kind: str) -> stmt.Function:
        name = self.consume(TokenType.IDENTIFIER, f"Expect {kind} name.")
        self.consume(TokenType.LEFT_PAREN, f"Expect '(' after {kind} name.")
        
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(parameters) >= 255:
                    self.error(self.peek(), "Can't have more than 255 parameters.")
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
                if not self.match(TokenType.COMMA):
                    break
                    
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after parameters.")
        self.consume(TokenType.LEFT_BRACE, f"Expect '{{' before {kind} body.")
        body = self.block()
        return stmt.Function(name, parameters, body)

    def var_declaration(self) -> stmt.Stmt:
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.")
        initializer = None
        if self.match(TokenType.EQUAL):
            initializer = self.expression()
        
        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return stmt.Var(name, initializer)

    def statement(self) -> stmt.Stmt:
        if self.match(TokenType.FOR): return self.for_statement()
        if self.match(TokenType.IF): return self.if_statement()
        if self.match(TokenType.PRINT): return self.print_statement()
        if self.match(TokenType.RETURN): return self.return_statement()
        if self.match(TokenType.WHILE): return self.while_statement()
        if self.match(TokenType.LEFT_BRACE): return stmt.Block(self.block())
        
        return self.expression_statement()

    def for_statement(self) -> stmt.Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")
        
        # 1. Initializer
        initializer = None
        if self.match(TokenType.SEMICOLON):
            pass # No initializer
        elif self.match(TokenType.VAR):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()
            
        # 2. Condition
        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")
        
        # 3. Increment
        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clauses.")
        
        body = self.statement()
        
        # --- Desugaring 'for' into 'while' ---
        # {
        #   var i = 0; // Initializer
        #   while (i < 10) { // Condition
        #     // Body
        #     print i;
        #     // Increment
        #     i = i + 1; 
        #   }
        # }
        
        if increment is not None:
            # Add increment to the end of the main body
            body = stmt.Block([body, stmt.Expression(increment)])
            
        if condition is None:
            condition = expr.Literal(True) # Infinite loop
        
        # Create the while loop
        body = stmt.While(condition, body)
        
        if initializer is not None:
            # Wrap the while loop in a block with the initializer
            body = stmt.Block([initializer, body])
            
        return body

    def if_statement(self) -> stmt.Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after if condition.")
        
        then_branch = self.statement()
        else_branch = None
        if self.match(TokenType.ELSE):
            else_branch = self.statement()
            
        return stmt.If(condition, then_branch, else_branch)

    def print_statement(self) -> stmt.Stmt:
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return stmt.Print(value)

    def return_statement(self) -> stmt.Stmt:
        keyword = self.previous()
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()
        
        self.consume(TokenType.SEMICOLON, "Expect ';' after return value.")
        return stmt.Return(keyword, value)

    def while_statement(self) -> stmt.Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after condition.")
        body = self.statement()
        
        return stmt.While(condition, body)

    def block(self) -> List[stmt.Stmt]:
        statements = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            statements.append(self.declaration())
            
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def expression_statement(self) -> stmt.Stmt:
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return stmt.Expression(value)

    def expression(self) -> expr.Expr:
        return self.assignment()

    def assignment(self) -> expr.Expr:
        e = self.logic_or()
        
        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()
            
            if isinstance(e, expr.Variable):
                name = e.name
                return expr.Assign(name, value)
            elif isinstance(e, expr.Get):
                get = e
                return expr.Set(get.object, get.name, value)
                
            self.error(equals, "Invalid assignment target.")
            
        return e

    def logic_or(self) -> expr.Expr:
        e = self.logic_and()
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logic_and()
            e = expr.Logical(e, operator, right)
        return e

    def logic_and(self) -> expr.Expr:
        e = self.equality()
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            e = expr.Logical(e, operator, right)
        return e

    def equality(self) -> expr.Expr:
        e = self.comparison()
        while self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self.previous()
            right = self.comparison()
            e = expr.Binary(e, operator, right)
        return e

    def comparison(self) -> expr.Expr:
        e = self.term()
        while self.match(TokenType.GREATER, TokenType.GREATER_EQUAL, TokenType.LESS, TokenType.LESS_EQUAL):
            operator = self.previous()
            right = self.term()
            e = expr.Binary(e, operator, right)
        return e

    def term(self) -> expr.Expr:
        e = self.factor()
        while self.match(TokenType.MINUS, TokenType.PLUS):
            operator = self.previous()
            right = self.factor()
            e = expr.Binary(e, operator, right)
        return e

    def factor(self) -> expr.Expr:
        e = self.unary()
        while self.match(TokenType.SLASH, TokenType.STAR):
            operator = self.previous()
            right = self.unary()
            e = expr.Binary(e, operator, right)
        return e

    def unary(self) -> expr.Expr:
        if self.match(TokenType.BANG, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return expr.Unary(operator, right)
        return self.call()

    def call(self) -> expr.Expr:
        e = self.primary()
        while True:
            if self.match(TokenType.LEFT_PAREN):
                e = self.finish_call(e)
            elif self.match(TokenType.DOT):
                name = self.consume(TokenType.IDENTIFIER, "Expect property name after '.'.")
                e = expr.Get(e, name)
            else:
                break
        return e

    def finish_call(self, callee: expr.Expr) -> expr.Expr:
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(arguments) >= 255:
                    self.error(self.peek(), "Can't have more than 255 arguments.")
                arguments.append(self.expression())
                if not self.match(TokenType.COMMA):
                    break
        
        paren = self.consume(TokenType.RIGHT_PAREN, "Expect ')' after arguments.")
        return expr.Call(callee, paren, arguments)

    def primary(self) -> expr.Expr:
        if self.match(TokenType.FALSE): return expr.Literal(False)
        if self.match(TokenType.TRUE): return expr.Literal(True)
        if self.match(TokenType.NIL): return expr.Literal(None)
        
        if self.match(TokenType.NUMBER, TokenType.STRING):
            return expr.Literal(self.previous().literal)
            
        if self.match(TokenType.SUPER):
            keyword = self.previous()
            self.consume(TokenType.DOT, "Expect '.' after 'super'.")
            method = self.consume(TokenType.IDENTIFIER, "Expect superclass method name.")
            return expr.Super(keyword, method)
            
        if self.match(TokenType.THIS):
            return expr.This(self.previous())
            
        if self.match(TokenType.IDENTIFIER):
            return expr.Variable(self.previous())
            
        if self.match(TokenType.LEFT_PAREN):
            e = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return expr.Grouping(e)
            
        raise self.error(self.peek(), "Expect expression.")

    # --- Error Handling & Helpers ---

    def match(self, *types: TokenType) -> bool:
        """Check if the current token is one of the given types. If so, consume it."""
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    def consume(self, type: TokenType, message: str) -> LoxToken:
        """Check if the current token is of the expected type. If so, consume it.
        If not, raise a parse error.
        """
        if self.check(type):
            return self.advance()
        raise self.error(self.peek(), message)

    def check(self, type: TokenType) -> bool:
        """Check if the current token is of the given type, without consuming it."""
        if self.is_at_end():
            return False
        return self.peek().type == type

    def advance(self) -> LoxToken:
        """Consume the current token and return it."""
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def is_at_end(self) -> bool:
        """Check if we've run out of tokens."""
        return self.peek().type == TokenType.EOF

    def peek(self) -> LoxToken:
        """Return the current token without consuming it."""
        return self.tokens[self.current]

    def previous(self) -> LoxToken:
        """Return the most recently consumed token."""
        return self.tokens[self.current - 1]

    def error(self, token: LoxToken, message: str) -> ParseError:
        """Report a parse error."""
        self.error_reporter.parse_error(token, message)
        self.had_error = True
        return ParseError()

    def synchronize(self):
        """Recover from a parse error by discarding tokens until a statement boundary."""
        self.advance()
        while not self.is_at_end():
            if self.previous().type == TokenType.SEMICOLON:
                return
                
            if self.peek().type in [
                TokenType.CLASS,
                TokenType.FUN,
                TokenType.VAR,
                TokenType.FOR,
                TokenType.IF,
                TokenType.WHILE,
                TokenType.PRINT,
                TokenType.RETURN,
            ]:
                return
                
            self.advance()