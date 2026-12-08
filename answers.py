"""Exact answer parsing and equivalence. Only a small mathematical grammar is accepted."""
import ast
import re
from dataclasses import dataclass

import sympy as s

X = s.Symbol("x")
T = s.Symbol("t")
NAMES = {"i": s.I, "I": s.I, "j": s.I, "pi": s.pi, "e": s.E, "E": s.E,
         "x": X, "t": T, "u": s.Symbol("u"), "v": s.Symbol("v")}
FUNCTIONS = {"sqrt": s.sqrt, "exp": s.exp, "cos": s.cos, "sin": s.sin}


def scalar(text):
    text = text.strip().replace("−", "-").replace("π", "pi").replace("^", "**")
    text = re.sub(r"(?<=[\d)])(?=[iIjtuvx(])", "*", text)
    text = re.sub(r"(?<=\d)\s+(?=[iIjtuvx])", "*", text)

    def visit(node, depth=0):
        if depth > 20:
            raise ValueError("Expression is too deeply nested.")
        match node:
            case ast.Constant(value=value) if type(value) in (int, float) and abs(value) <= 10**12:
                return s.Rational(str(value))
            case ast.Name(id=name) if name in NAMES:
                return NAMES[name]
            case ast.UnaryOp(op=op, operand=value) if isinstance(op, (ast.USub, ast.UAdd)):
                arg = visit(value, depth + 1)
                return -arg if isinstance(op, ast.USub) else arg
            case ast.BinOp(left=left, op=op, right=right):
                a, b = visit(left, depth + 1), visit(right, depth + 1)
                if isinstance(op, ast.Add):
                    return a + b
                if isinstance(op, ast.Sub):
                    return a - b
                if isinstance(op, ast.Mult):
                    return a * b
                if isinstance(op, ast.Div) and b != 0:
                    return a / b
                if isinstance(op, ast.Pow) and b.is_Rational and abs(b) <= 24 and b.q <= 24:
                    return a**b
            case ast.Call(func=ast.Name(id=name), args=[arg], keywords=[]) if name in FUNCTIONS:
                return FUNCTIONS[name](visit(arg, depth + 1))
        raise ValueError("Unsupported mathematical notation.")

    return visit(ast.parse(text, mode="eval").body)


def entries(text, separator=","):
    groups = []
    depth = start = 0
    for pos, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == separator and depth == 0:
            groups.append(text[start:pos])
            start = pos + 1
    groups.append(text[start:])
    return groups


def vector(text):
    text = text.strip().strip("[] ")
    if text.startswith("(") and text.endswith(")") and len(entries(text[1:-1])) > 1:
        text = text[1:-1]
    return s.Matrix([scalar(token) for token in entries(text)])


def array(text, columns=False):
    text = text.strip().replace("],", "];").replace("],[", "];[")
    rows = [vector(row) for row in entries(text, ";")]
    result = s.Matrix.hstack(*rows)
    return result if columns else result.T


def equal(a, b):
    if isinstance(a, s.MatrixBase):
        return a.shape == b.shape and all(equal(x, y) for x, y in zip(a, b))
    return s.simplify(s.expand_complex(a - b)) == 0 if not (a-b).free_symbols else s.simplify(a-b) == 0


def latex(value):
    if isinstance(value, s.MatrixBase):
        return s.latex(value, mat_delim="(", mat_str="matrix", imaginary_unit="i")
    return s.latex(value, imaginary_unit="i")


def math(value):
    return "$" + (value if isinstance(value, str) else latex(value)) + "$"


@dataclass
class Answer:
    value: object
    kind: str = "scalar"
    context: object = None
    display: str = ""

    def __post_init__(self):
        if self.kind == "scalar":
            self.value = s.sympify(self.value)

    def shown(self):
        if self.display:
            return self.display
        if self.kind in ("text", "proof"):
            return str(self.value)
        if self.kind == "set":
            return math(r"\left\{" + ", ".join(latex(v) for v in self.value) + r"\right\}")
        return math(self.value)

    def example(self):
        if self.kind in ("text", "proof"):
            return str(self.value)
        if self.kind == "set":
            return ", ".join(map(str, self.value))
        if isinstance(self.value, s.MatrixBase):
            if self.kind in ("vector", "eigenvector", "affine", "plane"):
                return ",".join(map(str, self.value))
            matrix = self.value.T if self.kind in ("basis", "orthonormal", "basis_subset", "basis_extension") else self.value
            return "; ".join(",".join(map(str, row)) for row in matrix.tolist())
        return str(self.value)

    @property
    def placeholder(self):
        return {"matrix": "Rows: a,b; c,d", "basis": "Vectors: a,b; c,d",
                "basis_subset": "Selected original vectors: a,b; c,d",
                "basis_extension": "Additional vectors: a,b; c,d",
                "orthonormal": "Vectors: a,b; c,d", "eigenvector": "Components: a,b",
                "vector": "Components separated by commas", "plane": "Coefficients: a,b,c,d",
                "line": "Point; direction (each a comma-separated vector)",
                "diagonal": "Rows of P: a,b; c,d", "set": "Separate values with commas",
                "affine": "Components in terms of t, u, v if needed",
                "proof": "Write your justification for self-assessment"}.get(self.kind, "Enter your answer")

    def check(self, text):
        if self.kind == "proof" or not text.strip() or len(text) > 800:
            return None
        try:
            return bool(self._check(text))
        except (ArithmeticError, ValueError, TypeError, SyntaxError, IndexError, AttributeError):
            return False

    def _check(self, text):
        kind, expected = self.kind, self.value
        if kind == "text":
            normalize = lambda value: re.sub(r"\s+", "", value).casefold()
            return normalize(text) == normalize(expected)
        if kind == "scalar":
            return equal(scalar(text), expected)
        if kind == "set":
            values = [scalar(token) for token in entries(text.strip().strip("{}[]"))]
            return all(any(equal(a,b) for b in expected) for a in values) and all(
                any(equal(a,b) for a in values) for b in expected)
        if kind in ("vector", "eigenvector", "affine"):
            given = vector(text)
            if given.shape != expected.shape:
                return False
            if kind == "vector":
                return equal(given, expected)
            if kind == "eigenvector":
                return any(given) and all(x.is_real for x in given) and equal(self.context * given, s.zeros(self.context.rows, 1))
            A, b = self.context
            if given.free_symbols - {NAMES[name] for name in ("t", "u", "v")} or not equal(A * given, b):
                return False
            if not all(x.subs({symbol: s.Symbol(str(symbol), real=True) for symbol in given.free_symbols}).is_real
                       for x in given):
                return False
            params = sorted(given.free_symbols, key=str)
            if not params:
                return A.rank() == A.cols
            coefficients = given.jacobian(params)
            return not coefficients.free_symbols and coefficients.rank() == A.cols - A.rank()
        if kind == "basis_extension":
            given = array(text, columns=True)
            return (given.shape == expected.shape and not given.free_symbols
                    and all(x.is_real for x in given)
                    and self.context.row_join(given).rank() == self.context.rows)
        if kind in ("basis", "orthonormal", "basis_subset"):
            given = array(text, columns=True)
            return (given.rows == expected.rows and given.cols == expected.cols and not given.free_symbols
                    and all(x.is_real for x in given) and given.rank() == expected.cols and given.row_join(expected).rank() == expected.cols
                    and (kind != "basis_subset" or all(any(equal(given[:,j], self.context[:,i])
                         for i in range(self.context.cols)) for j in range(given.cols)))
                    and (kind != "orthonormal" or equal(given.T * given, s.eye(given.cols))))
        if kind == "plane":
            given = vector(text)
            return given.shape == (4, 1) and all(x.is_real for x in given) and any(given[:3]) and expected.row_join(given).rank() == 1
        if kind == "line":
            given = array(text)
            a, v = expected.row(0).T, expected.row(1).T
            return (given.shape == expected.shape and all(x.is_real for x in given) and any(given.row(1))
                    and v.row_join(given.row(1).T).row_join(given.row(0).T - a).rank() == 1)
        given = array(text)
        if given.shape != expected.shape:
            return False
        if kind == "diagonal":
            return (all(x.is_real for x in given) and given.det() != 0
                    and (given.inv() * self.context * given).applyfunc(s.simplify).is_diagonal())
        return equal(given, expected)
