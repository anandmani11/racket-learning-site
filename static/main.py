from pathlib import Path
from primitives import create_global_env
from interpreter import clean_data, eval_exp
import js # type: ignore

def is_error(error):
    errors = [ValueError, SyntaxError, KeyError]
    for each in errors:
        if isinstance(error, each):
            return True
    return False

def test_file(tests, env):
    failed_tests = {}
    for test in tests:
        if len(test) == 3:
            actual = eval_exp(test[1], env)
            expected = eval_exp(test[2], env)
            if actual != expected:
                failed_tests[str(test)] = f"Expected {expected}, Got {actual}"
        else:
            failed_tests[str(test)] = f"Expected 3 Arguments, Given {len(test)}"
    return failed_tests

def run_code(raw_code):
    logic, tests = clean_data(raw_code)
    env = create_global_env()

    eval_outputs = []
    errors = []
    test_outputs = []    
    for exp in logic:
        evaluated = eval_exp(exp, env)
        if (evaluated != None):
            if (is_error(evaluated)):
                errors.append(evaluated)
            else:
                eval_outputs.append(evaluated)

    failed_tests = test_file(tests, env)
    if len(failed_tests) == 0:
        test_outputs.append(f"All {len(tests)} tests passed!")
    else:
        test_outputs.append(f"Ran {len(tests)} tests.\n{len(failed_tests)} of the {len(tests)} tests failed.")
        for test, fail in failed_tests.items():
            test_outputs.append([test, f"Test Failed, {fail}"])
    return [eval_outputs, test_outputs, errors]

js.window.run_code = run_code