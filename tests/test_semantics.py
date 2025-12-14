import sys
import os

# Add the parent directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lexer import Lexer
from src.parser import Parser
from src.semantics import SemanticAnalyzer

def run_test(name, code, expect_error=False):
    print(f"--- Running Test: {name} ---")
    print(f"Code:\n{code.strip()}")
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        analyzer = SemanticAnalyzer()
        analyzer.visit(ast)
        if expect_error:
            print("FAIL: Expected error but got success")
        else:
            print("PASS")
    except Exception as e:
        if expect_error:
            print(f"PASS: Caught expected error: {e}")
        else:
            print(f"FAIL: {e}")
    print("\n")

if __name__ == '__main__':
    # Test 1: Valid Declarations and Assignments
    code1 = """
    int a;
    a = 10;
    float b;
    b = 20.5;
    b = a;
    """
    run_test("Valid Types", code1)

    # Test 2: Undeclared Variable
    code2 = "a = 10;"
    run_test("Undeclared Var", code2, expect_error=True)

    # Test 3: Type Mismatch
    code3 = """
    int a;
    a = 20.5;
    """
    run_test("Type Mismatch", code3, expect_error=True)

    # Test 4: Scope
    code4 = """
    int a;
    if (1) {
        int b;
        b = 10;
    }
    b = 20; // Should fail, b is local to block
    """
    run_test("Scope Error", code4, expect_error=True)
