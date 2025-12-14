# -*- coding: utf-8 -*-
from src.lexer import Token

# --- AST Nodes ---
class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements
    def __repr__(self):
        return f"Program({self.statements})"

class Declaration(ASTNode):
    def __init__(self, type_name, identifier):
        self.type_name = type_name
        self.identifier = identifier
    def __repr__(self):
        return f"Decl({self.type_name}, {self.identifier})"

class Assignment(ASTNode):
    def __init__(self, identifier, expr):
        self.identifier = identifier
        self.expr = expr
    def __repr__(self):
        return f"Assign({self.identifier}, {self.expr})"

class IfStmt(ASTNode):
    def __init__(self, condition, then_stmt, else_stmt=None):
        self.condition = condition
        self.then_stmt = then_stmt
        self.else_stmt = else_stmt
    def __repr__(self):
        return f"If({self.condition}, {self.then_stmt}, {self.else_stmt})"

class WhileStmt(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body
    def __repr__(self):
        return f"While({self.condition}, {self.body})"

class PrintStmt(ASTNode):
    def __init__(self, expr):
        self.expr = expr
    def __repr__(self):
        return f"Print({self.expr})"

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements
    def __repr__(self):
        return f"Block({self.statements})"

class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    def __repr__(self):
        return f"BinOp({self.left}, {self.op}, {self.right})"

class Num(ASTNode):
    def __init__(self, token):
        self.token = token
        self.value = token.value
    def __repr__(self):
        return f"Num({self.value})"

class Var(ASTNode):
    def __init__(self, token):
        self.token = token
        self.name = token.value
    def __repr__(self):
        return f"Var({self.name})"

# --- Parser ---
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = -1
        self.current_token = None
        self.advance()

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = Token('EOF', None, -1, -1)

    def eat(self, token_type):
        if self.current_token.type == token_type:
            self.advance()
        else:
            self.error(f"Expected {token_type}, got {self.current_token.type}")

    def error(self, message):
        print(f"Syntax Error at Line {self.current_token.line}: {message}")
        raise Exception("Parser Error")

    def synchronize(self):
        self.advance()
        while self.current_token.type != 'EOF':
            if self.current_token.type == 'SEP' and self.current_token.value == ';':
                self.advance()
                return
            # Check for keywords that start statements
            if self.current_token.type == 'KEYWORD' and self.current_token.value in ('عدد', 'اشاریہ', 'اگر', 'جب', 'لکھو'):
                return
            self.advance()

    def parse(self):
        return self.program()

    def program(self):
        statements = []
        while self.current_token.type != 'EOF':
            try:
                stmt = self.statement()
                if stmt:
                    statements.append(stmt)
            except Exception as e:
                # In a real compiler, we might log this and continue.
                # Here we catch the specific "Parser Error" (or generic for now)
                # and synchronize to the next statement.
                self.synchronize()
        return Program(statements)

    def statement(self):
        if self.current_token.type == 'KEYWORD':
            val = self.current_token.value
            if val in ('عدد', 'اشاریہ'): # int, float
                return self.declaration()
            elif val == 'اگر': # if
                return self.if_stmt()
            elif val == 'جب': # while start
                return self.while_stmt()
            elif val == 'لکھو': # print
                return self.print_stmt()
            else:
                self.error(f"Unexpected keyword {val}")
        elif self.current_token.type == 'ID':
            return self.assignment()
        elif self.current_token.type == 'SEP' and self.current_token.value == '{':
            return self.block()
        else:
            self.error(f"Unexpected token {self.current_token}")

    def declaration(self):
        type_token = self.current_token
        self.advance() # eat type
        
        id_token = self.current_token
        self.eat('ID')
        
        if self.current_token.type == 'ASSIGN':
            self.advance()
            expr = self.expr()
            self.eat('SEP') # ;
            assign = Assignment(id_token.value, expr)
            decl = Declaration(type_token.value, id_token.value)
            return Block([decl, assign])
        
        self.eat('SEP') # ;
        return Declaration(type_token.value, id_token.value)

    def assignment(self):
        id_token = self.current_token
        self.eat('ID')
        self.eat('ASSIGN')
        expr = self.expr()
        self.eat('SEP') # ;
        return Assignment(id_token.value, expr)

    def if_stmt(self):
        self.eat('KEYWORD') # if (اگر)
        self.eat('SEP') # (
        cond = self.expr()
        self.eat('SEP') # )
        then_stmt = self.statement()
        
        else_stmt = None
        if self.current_token.type == 'KEYWORD' and self.current_token.value == 'ورنہ': # else
            self.advance()
            else_stmt = self.statement()
            
        return IfStmt(cond, then_stmt, else_stmt)

    def while_stmt(self):
        self.eat('KEYWORD') # eat 'جب'
        
        # Check for 'تک'
        if self.current_token.type == 'KEYWORD' and self.current_token.value == 'تک':
            self.advance()
        else:
            self.error("Expected 'تک' after 'جب'")

        self.eat('SEP') # (
        cond = self.expr()
        self.eat('SEP') # )
        body = self.statement()
        return WhileStmt(cond, body)

    def print_stmt(self):
        self.eat('KEYWORD') # print (لکھو)
        self.eat('SEP') # (
        expr = self.expr()
        self.eat('SEP') # )
        self.eat('SEP') # ;
        return PrintStmt(expr)

    def block(self):
        self.eat('SEP') # {
        statements = []
        while self.current_token.type != 'SEP' or self.current_token.value != '}':
            statements.append(self.statement())
        self.eat('SEP') # }
        return Block(statements)

    def expr(self):
        node = self.simple_expr()
        
        if self.current_token.type == 'RELOP':
            op = self.current_token
            self.advance()
            right = self.simple_expr()
            node = BinOp(node, op.value, right)
            
        return node

    def simple_expr(self):
        node = self.term()
        
        while self.current_token.type == 'OP' and self.current_token.value in ('+', '-'):
            op = self.current_token
            self.advance()
            right = self.term()
            node = BinOp(node, op.value, right)
            
        return node

    def term(self):
        node = self.factor()
        
        while self.current_token.type == 'OP' and self.current_token.value in ('*', '/'):
            op = self.current_token
            self.advance()
            right = self.factor()
            node = BinOp(node, op.value, right)
            
        return node

    def factor(self):
        token = self.current_token
        if token.type == 'OP' and token.value == '-':
            self.advance()
            node = self.factor()
            return BinOp(Num(Token('NUM_INT', 0, 0, 0)), '-', node)
        elif token.type == 'NUM_INT' or token.type == 'NUM_FLOAT':
            self.advance()
            return Num(token)
        elif token.type == 'ID':
            self.advance()
            return Var(token)
        elif token.type == 'SEP' and token.value == '(':
            self.advance()
            node = self.expr()
            self.eat('SEP') # )
            return node
        else:
            self.error(f"Unexpected token in factor: {token}")

if __name__ == '__main__':
    from src.lexer import Lexer
    code = """
    عدد a = 10;
    اگر (a > 5) {
        لکھو(a);
    } ورنہ {
        لکھو(0);
    }
    """
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    print(ast)
