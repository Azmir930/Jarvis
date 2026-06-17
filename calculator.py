import ast
import operator as op
import math
import re


# Supported operators
OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.FloorDiv: op.floordiv,
    ast.USub: op.neg,
}


def normalize_math_expression(expression: str) -> str:
    expression = expression.lower().strip()
    expression = re.sub(r'^(?:what\s+)+', '', expression)
    expression = re.sub(r'^(?:is|please|the)\s+', '', expression)
    expression = re.sub(r"\b(what is|what's|calculate|compute|evaluate|please|find|give me|how much is|solve|is)\b", '', expression)
    expression = expression.replace('^', '**')
    expression = re.sub(r'(?<=\d)\s*[xX]\s*(?=\d)', '*', expression)

    # Normalize explicit number-based math phrases before generic replacements.
    expression = re.sub(r'\b([0-9\.]+)\s*(?:divided\s+by|divide|division|over)\s*([0-9\.]+)', r'\1 / \2', expression)
    expression = re.sub(r'\b([0-9\.]+)\s+into\s+([0-9\.]+)', r'\2 / \1', expression)
    expression = re.sub(r'\b([0-9\.]+)\s*(?:square|squared)\b', r'\1 ** 2', expression)
    expression = re.sub(r'\b([0-9\.]+)\s*(?:cube|cubed)\b', r'\1 ** 3', expression)

    phrase_replacements = [
        (r'\bmultiplied by\b', '*'),
        (r'\btimes\b', '*'),
        (r'\bplus\b', '+'),
        (r'\bminus\b', '-'),
        (r'\bmodulo\b', '%'),
        (r'\bmod\b', '%'),
        (r'\bto the power of\b', '**'),
        (r'\bpower of\b', '**'),
        (r'\bsquared\b', '**2'),
        (r'\bcubed\b', '**3'),
    ]
    for pattern, replacement in phrase_replacements:
        expression = re.sub(pattern, replacement, expression)
    expression = re.sub(r'\b(?:the\s+)?(?:multiply|product)\s+of\s+([0-9\.]+)\s+and\s+([0-9\.]+)', r'\1 * \2', expression)
    expression = re.sub(r'\b(?:the\s+)?(?:sum|add|addition)\s+of\s+([0-9\.]+)\s+and\s+([0-9\.]+)', r'\1 + \2', expression)
    expression = re.sub(r'\b(?:the\s+)?(?:difference)\s+of\s+([0-9\.]+)\s+and\s+([0-9\.]+)', r'\1 - \2', expression)
    expression = re.sub(r'\b(?:the\s+)?(?:quotient|divide|division)\s+of\s+([0-9\.]+)\s+and\s+([0-9\.]+)', r'\1 / \2', expression)
    expression = re.sub(r'square root of\s*([0-9\.]+)', r'sqrt(\1)', expression)
    expression = re.sub(r'square root\s*([0-9\.]+)', r'sqrt(\1)', expression)
    expression = expression.strip()
    return expression



# Supported functions
FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "log": math.log10,
    "ln": math.log,
    "exp": math.exp,
    "factorial": math.factorial,
    "abs": abs,
    "round": round,
}


# Supported constants
CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def eval_expr(node):
    # Numbers
    if isinstance(node, ast.Constant):
        return node.value

    # Binary operations
    elif isinstance(node, ast.BinOp):
        left = eval_expr(node.left)
        right = eval_expr(node.right)
        return OPERATORS[type(node.op)](left, right)

    # Unary operations
    elif isinstance(node, ast.UnaryOp):
        return OPERATORS[type(node.op)](eval_expr(node.operand))

    # Function calls
    elif isinstance(node, ast.Call):
        func_name = node.func.id

        if func_name not in FUNCTIONS:
            raise ValueError(f"Function '{func_name}' is not allowed")

        args = [eval_expr(arg) for arg in node.args]
        return FUNCTIONS[func_name](*args)

    # Constants
    elif isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]

        raise ValueError(f"Unknown constant '{node.id}'")

    raise TypeError(f"Unsupported expression: {type(node)}")


def calculate(expression: str) -> str:
    try:
        expression = normalize_math_expression(expression)

        tree = ast.parse(expression, mode="eval")
        result = eval_expr(tree.body)

        return str(result)

    except Exception as e:
        return f"Calculation error: {e}"


if __name__ == "__main__":

    while True:
        expr = input("\nEnter expression: ")

        if expr.lower() == "exit":
            break

        print("Result:", calculate(expr))