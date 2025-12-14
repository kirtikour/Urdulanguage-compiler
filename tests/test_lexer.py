import sys
import os

# Add the parent directory to sys.path to allow importing src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lexer import Lexer

def run_test(name, code, expected_tokens=None):
    print(f"--- Running Test: {name} ---")
    print(f"Code:\n{code.strip()}")
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    print("Tokens:")
    for t in tokens:
        print(t)
    
    if expected_tokens:
        # Basic validation (checking types match)
        if len(tokens) != len(expected_tokens):
            print(f"FAIL: Expected {len(expected_tokens)} tokens, got {len(tokens)}")
            return
        
        for i, (tok, expected_type) in enumerate(zip(tokens, expected_tokens)):
            if tok.type != expected_type:
                print(f"FAIL at token {i}: Expected {expected_type}, got {tok.type}")
                return
        print("PASS")
    print("\n")

if __name__ == '__main__':
    # Test 1: Basic Declarations
    code1 = "int a = 10; float b = 20.5;"
    expected1 = ['KEYWORD', 'ID', 'ASSIGN', 'NUM_INT', 'SEP', 'KEYWORD', 'ID', 'ASSIGN', 'NUM_FLOAT', 'SEP', 'EOF']
    run_test("Declarations", code1, expected1)

    # Test 2: Control Flow & Operators
    code2 = """
    if (a >= 10) {
        b = a * 2;
    }
    """
    expected2 = [
        'KEYWORD', 'SEP', 'ID', 'RELOP', 'NUM_INT', 'SEP', 'SEP',
        'ID', 'ASSIGN', 'ID', 'OP', 'NUM_INT', 'SEP',
        'SEP', 'EOF'
    ]
    run_test("Control Flow", code2, expected2)

    # Test 3: Comments
    code3 = """
    // This is a comment
    int x; // Another comment
    """
    expected_3 = ['KEYWORD', 'ID', 'SEP', 'EOF']
    run_test("Comments", code3, expected_3)

    # Test 4: Lexical Error
    code4 = "int $ = 5;"
    # Should print error but continue
    run_test("Lexical Error", code4)
