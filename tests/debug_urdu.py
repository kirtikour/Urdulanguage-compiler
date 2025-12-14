# -*- coding: utf-8 -*-
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.lexer import Lexer

code = """
عدد a;
a = 10;
"""
print(f"Code: {code}")
lexer = Lexer(code)
tokens = lexer.tokenize()
for t in tokens:
    print(f"Type: {t.type}, Value: '{t.value}', Hex: {[hex(ord(c)) for c in str(t.value)]}")
