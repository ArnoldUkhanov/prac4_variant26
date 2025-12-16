import pytest

from cfg26.parser import parse
from cfg26.eval import eval_program
from cfg26.toml_out import to_toml_document
from cfg26.errors import ConfigSyntaxError, ConfigEvalError


def run(src: str):
    return eval_program(parse(src))


def test_line_comment_ignored():
    v = run('% hi\n#( 1.0 2.0 )')
    assert v == [1.0, 2.0]


def test_block_comment_ignored():
    v = run('--[[\ncomment\n]]\n#( "a" .5 )')
    assert v == ["a", 0.5]


def test_def_and_var_use_in_expr():
    v = run('def A := 1.0\n#( ${+ A 2.0} )')
    assert v == [3.0]


def test_nested_arrays_and_strings():
    v = run('#( "x" #( 1.0 2.0 #( "y" ) ) )')
    assert v == ["x", [1.0, 2.0, ["y"]]]


def test_ops_plus_variadic():
    v = run('def A := 1.0\n${+ A 2.0 3.0}')
    assert v == 6.0


def test_ops_mul_variadic():
    v = run('${* 2.0 3.0 4.0}')
    assert v == 24.0


def test_ops_minus_binary():
    v = run('${- 5.0 2.0}')
    assert v == 3.0


def test_ops_min_max():
    v = run('#( ${min 3.0 2.0 5.0} ${max() 3.0 2.0 5.0} )')
    assert v == [2.0, 5.0]


def test_error_undefined_const():
    with pytest.raises(ConfigEvalError):
        run('${+ X 1.0}')


def test_error_no_final_value():
    with pytest.raises(ConfigEvalError):
        run('def A := 1.0')


def test_syntax_error():
    with pytest.raises(ConfigSyntaxError):
        parse('#( 1.0  ) )')


def test_toml_output():
    src = '#( "a" 1.0 #( 2.5 ) )'
    v = run(src)
    out = to_toml_document(v)
    assert out.strip() == 'result = ["a", 1.0, [2.5]]'
