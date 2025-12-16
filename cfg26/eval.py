from __future__ import annotations

from typing import Any, Dict

from .errors import ConfigEvalError
from .parser import Program, Expr, Var, ValueOrVar


def _ensure_number(x: Any, ctx: str) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ConfigEvalError(f"{ctx}: ожидалось число, получено {type(x).__name__}")
    return float(x)


def _eval_value(v: ValueOrVar, env: Dict[str, Any]) -> Any:
    if isinstance(v, Var):
        if v.name not in env:
            raise ConfigEvalError(f"Неизвестная константа: {v.name}")
        return env[v.name]

    if isinstance(v, Expr):
        args = [_eval_value(a, env) for a in v.args]
        nums = [_ensure_number(a, f"Операция {v.kind}") for a in args]

        if v.kind == "+":
            return float(sum(nums))
        if v.kind == "*":
            out = 1.0
            for n in nums:
                out *= n
            return float(out)
        if v.kind == "-":
            if len(nums) != 2:
                raise ConfigEvalError("Операция '-' принимает ровно 2 аргумента")
            return float(nums[0] - nums[1])
        if v.kind == "min":
            return float(min(nums))
        if v.kind == "max":
            return float(max(nums))

        raise ConfigEvalError(f"Неизвестная операция: {v.kind}")

    if isinstance(v, list):
        return [_eval_value(x, env) for x in v]

    if isinstance(v, (float, str)):
        return v

    raise ConfigEvalError(f"Неподдерживаемое значение: {type(v).__name__}")


def eval_program(p: Program) -> Any:
    env: Dict[str, Any] = {}
    for d in p.defs:
        env[d.name] = _eval_value(d.value, env)

    if p.value is None:
        raise ConfigEvalError("В программе отсутствует финальное значение для вывода")

    return _eval_value(p.value, env)
