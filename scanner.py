from tokentype import TokenType
from lox_token import LoxToken

class Scanner:
    # Map keywords to their token types
    KEYWORDS = {
        "and": TokenType.AND,
        "class": TokenType.CLASS,
        "else": TokenType.ELSE,
        "false": TokenType.FALSE,
        "for": TokenType.FOR,
        "fun": TokenType.FUN,
        "if": TokenType.IF,
        "nil": TokenType.NIL,
        "or": TokenType.OR,
        "print": TokenType.PRINT,
        "return": TokenType.RETURN,
        "super": TokenType.SUPER,
        "this": TokenType.THIS,
        "true": TokenType.TRUE,
        "var": TokenType.VAR,
        "while": TokenType.WHILE,
    }

    def __init__(self, source: str, error_reporter):
        self.source = source
        self.tokens = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.error_reporter = error_reporter

    def scan_tokens(self) -> list[LoxToken]:
        """Scan all tokens from the source code."""
        while not self.is_at_end():
            # We are at the beginning of the next lexeme
            self.start = self.current
            self.scan_token()
        
        self.tokens.append(LoxToken(TokenType.EOF, "", None, self.line))
        return self.tokens

    def is_at_end(self) -> bool:
        """Check if we've reached the end of the source code."""
        return self.current >= len(self.source)

    def scan_token(self):
        """Scan a single token."""
        c = self.advance()
        
        if c == '(': self.add_token(TokenType.LEFT_PAREN)
        elif c == ')': self.add_token(TokenType.RIGHT_PAREN)
        elif c == '{': self.add_token(TokenType.LEFT_BRACE)
        elif c == '}': self.add_token(TokenType.RIGHT_BRACE)
        elif c == ',': self.add_token(TokenType.COMMA)
        elif c == '.': self.add_token(TokenType.DOT)
        elif c == '-': self.add_token(TokenType.MINUS)
        elif c == '+': self.add_token(TokenType.PLUS)
        elif c == ';': self.add_token(TokenType.SEMICOLON)
        elif c == '*': self.add_token(TokenType.STAR)
        elif c == '!': self.add_token(TokenType.BANG_EQUAL if self.match('=') else TokenType.BANG)
        elif c == '=': self.add_token(TokenType.EQUAL_EQUAL if self.match('=') else TokenType.EQUAL)
        elif c == '<': self.add_token(TokenType.LESS_EQUAL if self.match('=') else TokenType.LESS)
        elif c == '>': self.add_token(TokenType.GREATER_EQUAL if self.match('=') else TokenType.GREATER)
        elif c == '/':
            if self.match('/'):
                # A comment goes until the end of the line
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.SLASH)
        
        # Ignore whitespace
        elif c in (' ', '\r', '\t'):
            pass
        elif c == '\n':
            self.line += 1
            
        elif c == '"':
            self.string()
            
        elif self.is_digit(c):
            self.number()
            
        elif self.is_alpha(c):
            self.identifier()
            
        else:
            self.error_reporter(self.line, f"Unexpected character: {c}")

    def advance(self) -> str:
        """Consume and return the current character."""
        self.current += 1
        return self.source[self.current - 1]

    def add_token(self, type: TokenType, literal: object = None):
        """Create a token from the current lexeme."""
        text = self.source[self.start:self.current]
        self.tokens.append(LoxToken(type, text, literal, self.line))

    def match(self, expected: str) -> bool:
        """Conditionally advance if the current character matches."""
        if self.is_at_end():
            return False
        if self.source[self.current] != expected:
            return False
        
        self.current += 1
        return True

    def peek(self) -> str:
        """Look at the current character without consuming it."""
        if self.is_at_end():
            return '\0'
        return self.source[self.current]

    def peek_next(self) -> str:
        """Look at the character after the current one."""
        if self.current + 1 >= len(self.source):
            return '\0'
        return self.source[self.current + 1]

    def string(self):
        """Scan a string literal, handling escape sequences."""
        value_chars = []
        
        while self.peek() != '"' and not self.is_at_end():
            char = self.advance()
            
            if char == '\\':
                # --- Handle escape sequences ---
                if self.is_at_end():
                    self.error_reporter(self.line, "Unterminated string.")
                    return
                
                escape = self.advance() # The char *after* \
                
                if escape == 'n':
                    value_chars.append('\n')
                elif escape == '"':
                    value_chars.append('"')
                elif escape == '\\':
                    value_chars.append('\\')
                else:
                    # Unsupported escape. Pass both chars through.
                    # This means "\t" is treated as a literal '\' and 't'
                    self.error_reporter(self.line, f"Unsupported escape sequence '\\{escape}'.")
                    value_chars.append('\\')
                    value_chars.append(escape)
            
            elif char == '\n':
                # This supports multi-line strings
                self.line += 1
                value_chars.append(char)
                
            else: # Not a backslash or newline, just a normal char
                value_chars.append(char)

        # Check for unterminated string
        if self.is_at_end():
            self.error_reporter(self.line, "Unterminated string.")
            return
            
        # Consume the closing "
        self.advance()
        
        # Join the list of characters into the final string value
        value = "".join(value_chars)
        self.add_token(TokenType.STRING, value)
        
    def is_digit(self, c: str) -> bool:
        """Check if a character is a digit."""
        return '0' <= c <= '9'

    def number(self):
        """Scan a number literal."""
        while self.is_digit(self.peek()):
            self.advance()
            
        # Look for a fractional part
        if self.peek() == '.' and self.is_digit(self.peek_next()):
            # Consume the "."
            self.advance()
            
            while self.is_digit(self.peek()):
                self.advance()
        
        value = float(self.source[self.start:self.current])
        self.add_token(TokenType.NUMBER, value)

    def is_alpha(self, c: str) -> bool:
        """Check if a character is alphabetic or an underscore."""
        return ('a' <= c <= 'z') or ('A' <= c <= 'Z') or (c == '_')

    def is_alpha_numeric(self, c: str) -> bool:
        """Check if a character is alphanumeric or an underscore."""
        return self.is_alpha(c) or self.is_digit(c)

    def identifier(self):
        """Scan an identifier or keyword."""
        while self.is_alpha_numeric(self.peek()):
            self.advance()
            
        text = self.source[self.start:self.current]
        token_type = self.KEYWORDS.get(text, TokenType.IDENTIFIER)
        self.add_token(token_type)