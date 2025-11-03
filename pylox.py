import sys
from typing import List

from scanner import Scanner
from lox_parser import LoxParser
from resolver import Resolver
from interpreter import Interpreter
from lox_token import LoxToken
from tokentype import TokenType
from errors import LoxRuntimeError

class Lox:
    def __init__(self):
        # We create a single, persistent interpreter
        # to maintain global variable state in the REPL
        self.interpreter = Interpreter(self)
        self.had_error = False
        self.had_runtime_error = False

    def run_file(self, path: str):
        """Run Lox code from a file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                source = f.read()
            self.run(source)
            if self.had_error:
                sys.exit(65) # EX_DATAERR
            if self.had_runtime_error:
                sys.exit(70) # EX_SOFTWARE
        except FileNotFoundError:
            print(f"Error: Could not find file at {path}")
            sys.exit(66) # EX_NOINPUT
        except IOError as e:
            print(f"Error: Could not read file at {path}: {e}")
            sys.exit(66) # EX_NOINPUT

    def run_prompt(self):
        """Run an interactive REPL (Read-Eval-Print Loop)."""
        print("PyLox REPL. Press Ctrl+C or Ctrl+D to exit.")
        while True:
            try:
                line = input("> ")
                if not line:
                    continue # Handle empty input
                self.run(line)
                # Reset error flags for the next line in REPL
                self.had_error = False
                self.had_runtime_error = False
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.")
                break

    def run(self, source: str):
        """The core function to run Lox code."""
        # 1. Scanning (Lexing)
        scanner = Scanner(source, self.error)
        tokens: List[LoxToken] = scanner.scan_tokens()

        if self.had_error:
            return

        # 2. Parsing
        parser = LoxParser(tokens, self)
        statements = parser.parse()

        if self.had_error:
            return
            
        # 3. Static Resolution
        resolver = Resolver(self.interpreter, self)
        resolver.resolve_statements(statements)

        if self.had_error:
            return

        # 4. Interpretation
        self.interpreter.interpret(statements)


    # --- Error Reporting ---

    def error(self, line: int, message: str):
        """Reports a simple error."""
        self.report(line, "", message)

    def parse_error(self, token: LoxToken, message: str):
        """Reports an error at a specific token (parse-time)."""
        if token.type == TokenType.EOF:
            self.report(token.line, " at end", message)
        else:
            self.report(token.line, f" at '{token.lexeme}'", message)
            
    def runtime_error(self, error: LoxRuntimeError):
        """Reports a runtime error."""
        print(f"[line {error.token.line}] {error.message}", file=sys.stderr)
        self.had_runtime_error = True

    def report(self, line: int, where: str, message: str):
        """General error reporting utility."""
        print(f"[line {line}] Error{where}: {message}", file=sys.stderr)
        self.had_error = True


# --- Main Entry Point ---

def main():
    if len(sys.argv) > 2:
        print("Usage: pylox [script]")
        sys.exit(64) # EX_USAGE
    
    lox = Lox()
    if len(sys.argv) == 2:
        lox.run_file(sys.argv[1])
    else:
        lox.run_prompt()

if __name__ == "__main__":
    main()