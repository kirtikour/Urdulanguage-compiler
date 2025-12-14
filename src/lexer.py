# -*- coding: utf-8 -*-
import re

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', Line:{self.line}, Col:{self.column})"

class Lexer:
    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []
        self.current_char = ''
        self.pos = -1
        self.line = 1
        self.column = 0
        self.advance()

    def advance(self):
        self.pos += 1
        self.column += 1
        if self.pos < len(self.source_code):
            self.current_char = self.source_code[self.pos]
        else:
            self.current_char = None

    def tokenize(self):
        while self.current_char is not None:
            if self.current_char in ' \t\r':
                self.advance()
            elif self.current_char == '\n':
                self.line += 1
                self.column = 0
                self.advance()
            elif self.current_char == '/' and self.peek() == '/':
                self.skip_comment()
            elif self.current_char.isdigit():
                self.tokens.append(self.make_number())
            elif self.is_valid_identifier_start(self.current_char):
                self.tokens.append(self.make_identifier())
            elif self.current_char in '+-*/=<>!(){};':
                self.tokens.append(self.make_operator_or_separator())
            else:
                self.error(f"Illegal character '{self.current_char}'")
                self.advance()
        
        self.tokens.append(Token('EOF', None, self.line, self.column))
        return self.tokens

    def peek(self):
        peek_pos = self.pos + 1
        if peek_pos < len(self.source_code):
            return self.source_code[peek_pos]
        return None

    def skip_comment(self):
        while self.current_char is not None and self.current_char != '\n':
            self.advance()

    def make_number(self):
        num_str = ''
        start_col = self.column
        dot_count = 0
        
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                if dot_count == 1: break
                dot_count += 1
                num_str += '.'
            else:
                num_str += self.current_char
            self.advance()

        if dot_count == 0:
            return Token('NUM_INT', int(num_str), self.line, start_col)
        else:
            return Token('NUM_FLOAT', float(num_str), self.line, start_col)

    def is_valid_identifier_start(self, char):
        # Allow Urdu characters in identifiers/keywords
        # Basic range for Urdu/Arabic: \u0600-\u06FF
        return char.isalpha() or char == '_' or ('\u0600' <= char <= '\u06FF')

    def is_valid_identifier_char(self, char):
        return char.isalnum() or char == '_' or ('\u0600' <= char <= '\u06FF')

    def make_identifier(self):
        import unicodedata
        id_str = ''
        start_col = self.column
        
        while self.current_char is not None and self.is_valid_identifier_char(self.current_char):
            id_str += self.current_char
            self.advance()

        # Normalize to NFC to ensure consistent matching
        id_str = unicodedata.normalize('NFC', id_str)

        urdu_keywords = {'عدد', 'اشاریہ', 'اگر', 'ورنہ', 'جب', 'تک', 'لکھو'}
        urdu_keywords = {unicodedata.normalize('NFC', k) for k in urdu_keywords}
        
        token_type = 'KEYWORD' if id_str in urdu_keywords else 'ID'
        
        return Token(token_type, id_str, self.line, start_col)

    def make_operator_or_separator(self):
        char = self.current_char
        start_col = self.column
        
        if char == '=' and self.peek() == '=':
            self.advance(); self.advance()
            return Token('RELOP', '==', self.line, start_col)
        if char == '!' and self.peek() == '=':
            self.advance(); self.advance()
            return Token('RELOP', '!=', self.line, start_col)
        if char == '<' and self.peek() == '=':
            self.advance(); self.advance()
            return Token('RELOP', '<=', self.line, start_col)
        if char == '>' and self.peek() == '=':
            self.advance(); self.advance()
            return Token('RELOP', '>=', self.line, start_col)
            
        self.advance()
        
        if char in '+-*/':
            return Token('OP', char, self.line, start_col)
        if char in '=<>':
            if char == '=': return Token('ASSIGN', '=', self.line, start_col)
            return Token('RELOP', char, self.line, start_col)
        if char in '(){};':
            return Token('SEP', char, self.line, start_col)
            
        return Token('UNKNOWN', char, self.line, start_col)

    def error(self, message):
        print(f"Lexical Error at Line {self.line}, Column {self.column}: {message}")

if __name__ == '__main__':
    code = """
    عدد a = 10;
    اگر (a > 5) {
        لکھو(a);
    }
    """
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    for t in tokens:
        print(t)
