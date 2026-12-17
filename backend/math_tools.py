import ast
import math
import operator
from statistics import NormalDist

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FUNCS = {
    "sqrt": math.sqrt, "exp": math.exp, "log": math.log, "ln": math.log,
    "factorial": math.factorial, "abs": abs,
}
_CONSTS = {"pi": math.pi, "e": math.e}


def safe_eval(expression: str) -> float:
    """Evaluate a math expression without using eval() (which would be unsafe)."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large")
            return _OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Name) and node.id in _CONSTS:
            return _CONSTS[node.id]
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in _FUNCS):
            args = [ev(a) for a in node.args]
            if node.func.id == "factorial" and (args[0] > 170 or args[0] < 0):
                raise ValueError("Factorial argument out of range")
            return _FUNCS[node.func.id](*args)
        raise ValueError("Unsupported expression")

    return ev(ast.parse(expression.replace("^", "**"), mode="eval"))


def binomial(n: int, k: int, p: float) -> str:
    if not (0 <= k <= n) or not (0 <= p <= 1):
        return "Invalid input: need 0 <= k <= n and 0 <= p <= 1."
    pmf = math.comb(n, k) * p**k * (1 - p) ** (n - k)
    cdf = sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))
    return (
        f"Binomial(n={n}, p={p}): P(X={k}) = C({n},{k}) * {p}^{k} * {1-p:.4g}^{n-k} = {pmf:.6f}; "
        f"P(X<={k}) = {cdf:.6f}; P(X>={k}) = {1 - cdf + pmf:.6f}; "
        f"mean = np = {n*p:.4g}; variance = np(1-p) = {n*p*(1-p):.4g}"
    )


def poisson(lam: float, k: int) -> str:
    if lam <= 0 or k < 0:
        return "Invalid input: need lambda > 0 and k >= 0."
    pmf = math.exp(-lam) * lam**k / math.factorial(k)
    cdf = sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
    return (
        f"Poisson(lambda={lam}): P(X={k}) = e^-{lam} * {lam}^{k} / {k}! = {pmf:.6f}; "
        f"P(X<={k}) = {cdf:.6f}; P(X>={k}) = {1 - cdf + pmf:.6f}; mean = variance = {lam}"
    )


def normal(mean: float, std: float, x: float) -> str:
    if std <= 0:
        return "Invalid input: std must be positive."
    d = NormalDist(mean, std)
    z = (x - mean) / std
    return (
        f"Normal(mean={mean}, std={std}): z = (x - mean)/std = {z:.4f}; "
        f"P(X<={x}) = {d.cdf(x):.6f}; P(X>{x}) = {1 - d.cdf(x):.6f}"
    )


def discrete_mean_variance(values: list[float], probabilities: list[float]) -> str:
    if len(values) != len(probabilities) or not values:
        return "Invalid input: values and probabilities must have the same length."
    total = sum(probabilities)
    if abs(total - 1) > 1e-6:
        return f"Probabilities must add up to 1, but they add up to {total}."
    mean = sum(v * p for v, p in zip(values, probabilities))
    ex2 = sum(v * v * p for v, p in zip(values, probabilities))
    var = ex2 - mean**2
    return (
        f"E[X] = sum(x*p) = {mean:.6f}; E[X^2] = {ex2:.6f}; "
        f"Var(X) = E[X^2] - E[X]^2 = {var:.6f}; std = {math.sqrt(var):.6f}"
    )
def distribution_points(dist: str, a: float, b: float = 0.0):
    """Points for charting: returns (x_values, y_values, summary)."""
    if dist == "binomial":  # a = n, b = p
        n, p = int(a), b
        xs = list(range(n + 1))
        ys = [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in xs]
        summary = f"Binomial(n={n}, p={p:.2f}): mean = np = {n*p:.3g}, variance = np(1-p) = {n*p*(1-p):.3g}"
    elif dist == "poisson":  # a = lambda
        lam = a
        top = int(lam + 5 * math.sqrt(lam) + 5)
        xs = list(range(top + 1))
        ys = [math.exp(-lam) * lam**k / math.factorial(k) for k in xs]
        summary = f"Poisson(lambda={lam}): mean = variance = {lam}"
    elif dist == "normal":  # a = mean, b = std
        d = NormalDist(a, b)
        xs = [round(a - 4 * b + i * (8 * b) / 80, 4) for i in range(81)]
        ys = [d.pdf(x) for x in xs]
        summary = f"Normal(mean={a}, std={b}): about 68% of values lie within [{a-b:.3g}, {a+b:.3g}]"
    else:
        raise ValueError("Unknown distribution")
    return xs, ys, summary