import sys
import os

# Add the parent directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lexer import Lexer
from src.parser import Parser

def run_test(name, code):
    print(f"--- Running Test: {name} ---")
    print(f"Code:\n{code.strip()}")
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        print("AST:")
        print(ast)
        print("PASS")
    except Exception as e:
        print(f"FAIL: {e}")
    print("\n")

if __name__ == '__main__':
    # Test 1: Basic Declarations and Assignments
    code1 = """
    int a;
    a = 10;
    float b = 20.5;
    """
    run_test("Declarations", code1)

    # Test 2: Control Flow
    code2 = """
    if (a > 5) {
        print(a);
    } else {
        print(0);
    }
    """
    run_test("If-Else", code2)

    # Test 3: While Loop
    code3 = """
    while (x < 10) {
        x = x + 1;
    }
    """
    run_test("While", code3)

    # Test 4: Syntax Error
    code4 = "if (a > 5) print(a);" # Missing braces for block (our grammar requires block for if/while body? No, Stmt -> Block | ... but IfStmt -> if (...) Stmt. So single stmt is allowed if Stmt allows it. Stmt -> PrintStmt. So this should be valid if PrintStmt is valid.)
    # Wait, my grammar says `IfStmt -> if ( Expr ) Stmt IfPrime`. Stmt includes PrintStmt.
    # Let's test a real error: missing semicolon.
    code4_error = "a = 10"
    run_test("Syntax Error", code4_error)
