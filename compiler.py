import sys
import os
from src.lexer import Lexer
from src.parser import Parser
from src.semantics import SemanticAnalyzer
from src.icg import ICGGenerator

sys.stdout.reconfigure(encoding='utf-8')

def compile_file(filepath):
    print(f"Compiling {filepath}...")
    try:
        with open(filepath, 'rb') as f:
            code = f.read().decode('utf-8')
        
        print("\n--- Lexical Analysis ---")
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        for t in tokens:
            print(t)
            
        print("\n--- Parsing ---")
        parser = Parser(tokens)
        ast = parser.parse()
        print("Parse Tree (AST):")
        print(ast)
        
        print("\n--- Semantic Analysis ---")
        analyzer = SemanticAnalyzer()
        analyzer.visit(ast)
        print("Semantic Checks Passed.")
        
        print("\n--- Intermediate Code Generation ---")
        icg = ICGGenerator()
        icg.generate(ast)
        icg.print_code()
        
        print("\nCompilation Successful!")
        
    except Exception as e:
        print(f"\nCompilation Failed: {e}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python compiler.py <source_file>")
    else:
        compile_file(sys.argv[1])
