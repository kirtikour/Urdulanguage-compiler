class SimpleVM:
    def __init__(self, quadruples):
        self.quadruples = quadruples
        self.memory = {}
        self.labels = {}
        self.output = []
        self.ip = 0 # Instruction Pointer

    def run(self):
        self.output = []
        self.memory = {}
        self.ip = 0
        
        # Pass 1: Collect Labels
        for idx, quad in enumerate(self.quadruples):
            op, arg1, _, _ = quad
            if op == 'LABEL':
                self.labels[arg1] = idx

        # Pass 2: Execute
        while self.ip < len(self.quadruples):
            op, arg1, arg2, res = self.quadruples[self.ip]
            
            try:
                if op == 'ASSIGN':
                    val = self.get_value(arg1)
                    self.memory[res] = val
                    
                elif op == 'ADD':
                    self.memory[res] = self.get_value(arg1) + self.get_value(arg2)
                elif op == 'SUB':
                    self.memory[res] = self.get_value(arg1) - self.get_value(arg2)
                elif op == 'MUL':
                    self.memory[res] = self.get_value(arg1) * self.get_value(arg2)
                elif op == 'DIV':
                    self.memory[res] = self.get_value(arg1) / self.get_value(arg2)
                    
                elif op == 'LT':
                    self.memory[res] = self.get_value(arg1) < self.get_value(arg2)
                elif op == 'GT':
                    self.memory[res] = self.get_value(arg1) > self.get_value(arg2)
                elif op == 'LE':
                    self.memory[res] = self.get_value(arg1) <= self.get_value(arg2)
                elif op == 'GE':
                    self.memory[res] = self.get_value(arg1) >= self.get_value(arg2)
                elif op == 'EQ':
                    self.memory[res] = self.get_value(arg1) == self.get_value(arg2)
                elif op == 'NE':
                    self.memory[res] = self.get_value(arg1) != self.get_value(arg2)
                    
                elif op == 'JMP':
                    self.ip = self.labels[res]
                    continue # Skip incrementing ip
                elif op == 'JMP_FALSE':
                    cond = self.get_value(arg1)
                    if not cond:
                        self.ip = self.labels[res]
                        continue
                        
                elif op == 'PRINT':
                    val = self.get_value(arg1)
                    self.output.append(str(val))
                    
                elif op == 'LABEL':
                    pass
                    
            except Exception as e:
                self.output.append(f"Runtime Error: {e}")
                break
                
            self.ip += 1
            
        return "\n".join(self.output)

    def get_value(self, arg):
        # If it's a number literal
        if isinstance(arg, (int, float)):
            return arg
            
        # Try to parse string literal
        try:
            if '.' in str(arg):
                return float(arg)
            else:
                return int(arg)
        except ValueError:
            pass

        # If it's a variable/temp in memory
        if arg in self.memory:
            return self.memory[arg]
            
        raise Exception(f"Undefined variable: {arg}")
