from src.parser import *

class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent

    def define(self, name, type_name):
        self.symbols[name] = type_name

    def lookup(self, name):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None

class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_Declaration(self, node):
        if self.current_scope.lookup(node.identifier) and node.identifier in self.current_scope.symbols:
            raise Exception(f"Semantic Error: Variable '{node.identifier}' already declared in this scope.")
        self.current_scope.define(node.identifier, node.type_name)

    def visit_Assignment(self, node):
        var_type = self.current_scope.lookup(node.identifier)
        if not var_type:
            raise Exception(f"Semantic Error: Variable '{node.identifier}' not declared.")
        
        expr_type = self.visit(node.expr)
        if var_type != expr_type:
            # Allow int (عدد) to float (اشاریہ) promotion
            if var_type == 'اشاریہ' and expr_type == 'عدد':
                pass 
            else:
                raise Exception(f"Semantic Error: Type mismatch. Cannot assign {expr_type} to {var_type} '{node.identifier}'.")

    def visit_IfStmt(self, node):
        self.visit(node.condition)
        self.visit(node.then_stmt)
        if node.else_stmt:
            self.visit(node.else_stmt)

    def visit_WhileStmt(self, node):
        self.visit(node.condition)
        self.visit(node.body)

    def visit_PrintStmt(self, node):
        self.visit(node.expr)

    def visit_Block(self, node):
        previous_scope = self.current_scope
        self.current_scope = SymbolTable(previous_scope)
        for stmt in node.statements:
            self.visit(stmt)
        self.current_scope = previous_scope

    def visit_BinOp(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        if node.op in ['+', '-', '*', '/']:
            if left_type == 'اشاریہ' or right_type == 'اشاریہ':
                return 'اشاریہ'
            return 'عدد'
        elif node.op in ['<', '>', '<=', '>=', '==', '!=']:
            return 'bool' 
        return 'عدد'

    def visit_Num(self, node):
        if isinstance(node.value, int):
            return 'عدد'
        return 'اشاریہ'

    def visit_Var(self, node):
        var_type = self.current_scope.lookup(node.name)
        if not var_type:
            raise Exception(f"Semantic Error: Variable '{node.name}' not declared.")
        return var_type

if __name__ == '__main__':
    from src.lexer import Lexer
    from src.parser import Parser
    
    code = """
    عدد a;
    a = 10;
    اشاریہ b;
    b = 20.5;
    b = a; 
    """
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    analyzer = SemanticAnalyzer()
    try:
        analyzer.visit(ast)
        print("Semantic Analysis Passed")
    except Exception as e:
        print(e)
