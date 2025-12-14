from src.parser import *

class ICGGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, op, arg1, arg2, result):
        self.code.append((op, arg1, arg2, result))

    def generate(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_Program(self, node):
        for stmt in node.statements:
            self.generate(stmt)
        return self.code

    def visit_Declaration(self, node):
        # Declarations don't generate code unless initialized, but we handled init as Assign
        pass

    def visit_Assignment(self, node):
        expr_addr = self.generate(node.expr)
        self.emit('ASSIGN', expr_addr, None, node.identifier)

    def visit_IfStmt(self, node):
        cond_addr = self.generate(node.condition)
        label_else = self.new_label()
        label_end = self.new_label()
        
        self.emit('JMP_FALSE', cond_addr, None, label_else)
        self.generate(node.then_stmt)
        self.emit('JMP', None, None, label_end)
        
        self.emit('LABEL', label_else, None, None)
        if node.else_stmt:
            self.generate(node.else_stmt)
        
        self.emit('LABEL', label_end, None, None)

    def visit_WhileStmt(self, node):
        label_start = self.new_label()
        label_end = self.new_label()
        
        self.emit('LABEL', label_start, None, None)
        cond_addr = self.generate(node.condition)
        self.emit('JMP_FALSE', cond_addr, None, label_end)
        
        self.generate(node.body)
        self.emit('JMP', None, None, label_start)
        
        self.emit('LABEL', label_end, None, None)

    def visit_PrintStmt(self, node):
        expr_addr = self.generate(node.expr)
        self.emit('PRINT', expr_addr, None, None)

    def visit_Block(self, node):
        for stmt in node.statements:
            self.generate(stmt)

    def visit_BinOp(self, node):
        addr1 = self.generate(node.left)
        addr2 = self.generate(node.right)
        temp = self.new_temp()
        
        op_map = {
            '+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV',
            '<': 'LT', '>': 'GT', '<=': 'LE', '>=': 'GE',
            '==': 'EQ', '!=': 'NE'
        }
        opcode = op_map.get(node.op, node.op)
        self.emit(opcode, addr1, addr2, temp)
        return temp

    def visit_Num(self, node):
        return str(node.value)

    def visit_Var(self, node):
        return node.name

    def print_code(self):
        print("Intermediate Code (Quadruples):")
        print(f"{'Op':<10} {'Arg1':<10} {'Arg2':<10} {'Result':<10}")
        print("-" * 45)
        for op, arg1, arg2, res in self.code:
            arg1 = str(arg1) if arg1 is not None else ""
            arg2 = str(arg2) if arg2 is not None else ""
            res = str(res) if res is not None else ""
            print(f"{op:<10} {arg1:<10} {arg2:<10} {res:<10}")

if __name__ == '__main__':
    from src.lexer import Lexer
    from src.parser import Parser
    
    code = """
    int a;
    a = 10;
    if (a > 5) {
        a = a + 1;
    } else {
        a = 0;
    }
    """
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    icg = ICGGenerator()
    icg.generate(ast)
    icg.print_code()
