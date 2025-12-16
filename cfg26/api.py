from __future__ import annotations

from typing import Any

from .parser import parse
from .eval import eval_program
from .toml_out import to_toml_document


def parse_and_eval(src: str) -> Any:
    return eval_program(parse(src))


def to_toml(value: Any) -> str:
    return to_toml_document(value)
