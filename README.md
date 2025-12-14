# Urdu Mini Compiler

A custom compiler for **UrduLang**, an imperative programming language using Urdu keywords. This project implements all phases of a compiler: Lexical Analysis, Parsing, Semantic Analysis, and Intermediate Code Generation.

## Directory Structure

```text
compiler/
├── compiler.py                 # Main driver script
├── example.urdu                # Valid example program
├── error_example.urdu          # Example with syntax errors (Panic Mode)
├── semantic_error_example.urdu # Example with semantic errors
├── project_report.doc          # Project Report (Word format)
├── project_report.md           # Project Report (Markdown format)
├── src/                        # Source code package
│   ├── __init__.py
│   ├── lexer.py                # Lexical Analyzer
│   ├── parser.py               # Recursive Descent Parser
│   ├── semantics.py            # Semantic Analyzer
│   └── icg.py                  # Intermediate Code Generator
└── tests/                      # Unit tests
    ├── test_lexer.py
    ├── test_parser.py
    └── ...
```

## Prerequisites
-   **Python 3.x**
-   No external libraries required (uses standard library).

## How to Run

**Note:** Use the `-X utf8` flag to ensure correct handling of Urdu characters on Windows.

### 1. Run the Example Program
To see the full compilation pipeline (Lexing -> Parsing -> Semantics -> ICG):
```bash
python -X utf8 compiler.py example.urdu
```

### 2. Test Error Recovery (Panic Mode)
To see how the parser handles syntax errors:
```bash
python -X utf8 compiler.py error_example.urdu
```

### 3. Test Semantic Errors
To see type checking and scope errors:
```bash
python -X utf8 compiler.py semantic_error_example.urdu
```

## Features
-   **Urdu Keywords:** `اگر` (if), `ورنہ` (else), `جب ... تک` (while), `لکھو` (print).
-   **Types:** `عدد` (int), `اشاریہ` (float).
-   **Error Handling:** Panic Mode Recovery for syntax errors.
-   **Output:** Three-Address Code (TAC).
