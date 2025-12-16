from __future__ import annotations

from typing import Any


def _toml_escape_string(s: str) -> str:
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return f"\"{s}\""


def _dump_value(v: Any) -> str:
    if isinstance(v, (int, float)):
        v = float(v)
        if v != v or v in (float("inf"), float("-inf")):
            raise ValueError("NaN/Inf нельзя сериализовать в TOML")
        if v.is_integer():
            return f"{int(v)}.0"
        return repr(v)
    if isinstance(v, str):
        return _toml_escape_string(v)
    if isinstance(v, list):
        inner = ", ".join(_dump_value(x) for x in v)
        return f"[{inner}]"
    raise ValueError(f"Нельзя сериализовать тип {type(v).__name__} в TOML")


def to_toml_document(result: Any) -> str:
    return f"result = {_dump_value(result)}\n"
