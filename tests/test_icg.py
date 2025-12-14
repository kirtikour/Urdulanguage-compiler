import sys
import os

# Add the parent directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lexer import Lexer
from src.parser import Parser
from src.icg import ICGGenerator

def run_test(name, code):
    print(f"--- Running Test: {name} ---")
    print(f"Code:\n{code.strip()}")
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        icg = ICGGenerator()
        icg.generate(ast)
        icg.print_code()
        print("PASS")
    except Exception as e:
        print(f"FAIL: {e}")
    print("\n")

if __name__ == '__main__':
    # Test 1: Arithmetic
    code1 = """
    int a;
    a = 10 + 20 * 3;
    """
    run_test("Arithmetic", code1)

    # Test 2: If-Else
    code2 = """
    if (a > 10) {
        b = 1;
    } else {
        b = 0;
    }
    """
    run_test("If-Else", code2)

    # Test 3: While Loop
    code3 = """
    while (i < 10) {
        i = i + 1;
    }
    """
    run_test("While Loop", code3)
