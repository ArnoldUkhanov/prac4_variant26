from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Union

from lark import Lark, Transformer, Token

from .errors import ConfigSyntaxError


GRAMMAR = r"""
?start: program
program: stmt* value?    -> program

stmt: "def" NAME ":=" value   -> def_stmt

?value: expr
      | array
      | NUMBER                -> number
      | STRING                -> string

array: "#(" value* ")"        -> array

expr: "${" expr_inner "}"     -> expr

?expr_inner: op
?op: add | sub | mul | minf | maxf

add: "+" arg arg+             -> add
sub: "-" arg arg              -> sub
mul: "*" arg arg+             -> mul
minf: MIN arg arg+            -> minf
maxf: MAX arg arg+            -> maxf

?arg: value
    | NAME                    -> var

MIN: "min" | "min()"
MAX: "max" | "max()"

NAME: /[a-zA-Z]+/
NUMBER: /\d*\.\d+/
STRING: ESCAPED_STRING

%import common.ESCAPED_STRING
%import common.WS
%ignore WS

LINE_COMMENT: /%[^\n]*/
%ignore LINE_COMMENT

BLOCK_COMMENT: /--\[\[[\s\S]*?\]\]/
%ignore BLOCK_COMMENT
"""

_parser = Lark(GRAMMAR, start="start", parser="lalr", maybe_placeholders=False)


@dataclass(frozen=True)
class Program:
    defs: List["Def"]
    value: Optional["Value"]


@dataclass(frozen=True)
class Def:
    name: str
    value: "Value"


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Expr:
    kind: str
    args: List["ValueOrVar"]


Value = Union[float, str, List["Value"], Expr]
ValueOrVar = Union[Value, Var]


class _ToAst(Transformer):
    def program(self, items):
        defs = []
        value = None
        for it in items:
            if isinstance(it, Def):
                defs.append(it)
            else:
                value = it
        return Program(defs=defs, value=value)

    def def_stmt(self, items):
        name = str(items[0])
        return Def(name=name, value=items[1])

    def number(self, items):
        return float(str(items[0]))

    def string(self, items):
        # ESCAPED_STRING: token includes quotes; decode basic escapes
        s = str(items[0])
        return bytes(s[1:-1], "utf-8").decode("unicode_escape")

    def array(self, items):
        return list(items)

    def var(self, items):
        return Var(name=str(items[0]))

    def expr(self, items):
        return items[0]

    def add(self, items):
        return Expr(kind="+", args=list(items))

    def sub(self, items):
        return Expr(kind="-", args=list(items))

    def mul(self, items):
        return Expr(kind="*", args=list(items))

    def minf(self, items):
        # items[0] is MIN token
        return Expr(kind="min", args=list(items[1:]))

    def maxf(self, items):
        # items[0] is MAX token
        return Expr(kind="max", args=list(items[1:]))

    def NAME(self, tok: Token):
        return tok

    def MIN(self, tok: Token):
        return tok

    def MAX(self, tok: Token):
        return tok


_transformer = _ToAst()


def parse(text: str) -> Program:
    try:
        tree = _parser.parse(text)
        return _transformer.transform(tree)
    except Exception as e:
        raise ConfigSyntaxError(str(e)) from e
