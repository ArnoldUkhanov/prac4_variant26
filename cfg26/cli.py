from __future__ import annotations

import sys

from .parser import parse
from .eval import eval_program
from .toml_out import to_toml_document
from .errors import ConfigSyntaxError, ConfigEvalError


def main() -> None:
    src = sys.stdin.read()
    try:
        program = parse(src)
        value = eval_program(program)
        sys.stdout.write(to_toml_document(value))
    except (ConfigSyntaxError, ConfigEvalError) as e:
        sys.stderr.write(f"ERROR: {e}\n")
        raise SystemExit(2)
