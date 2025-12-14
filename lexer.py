import re

# --- 1. DEFINE TOKENS ---
TOKENS = [
    # Fixed the Urdu Keywords tuple format
    ('KEYWORD', r'سلسلہ|جھوٹ|سچ|واپس|فنکشن|جب تک|ورنہ|اگر|لکھو'),
    ('IDENTIFIER', r'[a-zA-Z_]\w*'),        # Identifiers (starts with letter)
    ('NUMBER', r'\d+'),                      # Numbers (integers)
    ('STRING', r'"[^"]*"'),                  # Strings in double quotes
    ('OPERATOR', r'[+\-*/=<>!]+'),           # Operators
    ('PUNCTUATION', r'[()\[\]{}.,،]'),      # Punctuation (including Urdu comma)
    ('WHITESPACE', r'\s+'),                  # Whitespace
]

# Compile token patterns
token_patterns = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKENS)

# Global variables for Symbol Table
symbol_table = {}
symbol_id = 1

# --- 2. LEXER FUNCTION ---
def lexer(code):
    global symbol_id
    tokens = []
    position = 1
    
    # Iterate through all matches in the code string
    for match in re.finditer(token_patterns, code):
        token_type = match.lastgroup
        token_value = match.group(token_type)
        
        if token_type == 'WHITESPACE':
            continue  # Skip spaces
            
        # Handle identifiers
        if token_type == 'IDENTIFIER':
            if token_value not in symbol_table:
                symbol_table[token_value] = symbol_id
                symbol_id += 1
            # Append tuple: (Type, Value, ID, Position)
            tokens.append((token_type, token_value, symbol_table[token_value], position))
        else:
            # Append tuple: (Type, Value, Position)
            tokens.append((token_type, token_value, position))
            
        position += 1
        
    return tokens

# --- 3. HELPER FUNCTIONS FOR PRINTING ---
def print_tokens(tokens):
    print("Generated Tokens:")
    for token in tokens:
        if token[0] == 'IDENTIFIER':
            # Format: Value (Type, ID)
            print(f"  {token[1]} ({token[0]}, ID: {token[2]})")
        else:
            # Format: Value (Type)
            print(f"  {token[1]} ({token[0]})")

def print_symbol_table():
    if symbol_table:
        print("Symbol Table:")
        print("  ID\tName")
        print("  --\t----")
        for name, pid in symbol_table.items():
            print(f"  {pid}\t{name}")
    else:
        print("Symbol Table is empty.")

# --- 4. TEST EXECUTION ---

# Example 1
code_example_1 = '2 - 2 لکھو'
print("--- Example 1 ---")
print(f"Input: {code_example_1}")
tokens_1 = lexer(code_example_1)
print_tokens(tokens_1)
# Note: Symbol table will be empty here because there are no variables (Identifiers), only numbers.
print_symbol_table() 

print("\n" + "="*30 + "\n")

# Clear symbol table for the next test
symbol_table.clear()
symbol_id = 1

# Example 2
# Note: I fixed the input string syntax slightly to match standard spacing
code_example_2 = 'اگر (a == 10) { فنکشن add(x, y) { واپس x + y } }'

print("--- Example 2 ---")
print(f"Input: {code_example_2}")
tokens_2 = lexer(code_example_2)
print_tokens(tokens_2)
print_symbol_table()