import ast
import operator as op

# Supported operators for safe arithmetic
ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}

def _eval_node(node):
    if isinstance(node, ast.Constant):  # Numbers like 42, 3.14
        if isinstance(node.value, (int, float)):
            return node.value
        raise TypeError("Only numeric constants allowed")
    elif isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](left, right)
        raise ValueError(f"Operator {op_type} is not supported")
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](operand)
        raise ValueError(f"Operator {op_type} is not supported")
    else:
        raise TypeError(f"Unsupported syntax: {type(node)}")

def calculate_metric(expression: str) -> str:
    """
    Safely calculates a mathematical expression using an AST parser.
    Example: '((110 - 80) / 80) * 100' -> '37.50'
    """
    if not expression or not expression.strip():
        return "No calculation required"
    
    clean_expr = expression.strip().replace(",", "")
    try:
        node = ast.parse(clean_expr, mode='eval')
        result = _eval_node(node.body)
        if isinstance(result, float):
            return f"{result:.2f}"
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"