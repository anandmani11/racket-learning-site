from pathlib import Path
from primitives import create_global_env
from interpreter import clean_data, eval_exp
import js


def call_plain_racket_code(code):
    env = create_global_env()
    return eval_exp(clean_data(code)[0][0], env)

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

def run_file(file_name):
    raw_code = Path(file_name).read_text(encoding="utf-8")
    logic, tests = clean_data(raw_code)
    env = create_global_env()

    print("\nOutputs:\n")
    
    for exp in logic:
        evaluated = eval_exp(exp, env)
        if (evaluated != None):
            print(evaluated)

    print("\nTesting:\n")

    failed_tests = test_file(tests, env)
    if len(failed_tests) == 0:
        print(f"All {len(tests)} tests passed!")
    else:
        print(f"\nRan {len(tests)} tests.")
        print(f"{len(failed_tests)} of the {len(tests)} tests failed.\n")
        for test, fail in failed_tests.items():
            print(test)
            print(f"Test Failed, {fail}")
        print("\n\n\n")


def run_code(raw_code):
    logic, tests = clean_data(raw_code)
    env = create_global_env()

    eval_outputs = []
    test_outputs = []    
    for exp in logic:
        evaluated = eval_exp(exp, env)
        if (evaluated != None):
            eval_outputs.append(evaluated)

    failed_tests = test_file(tests, env)
    if len(failed_tests) == 0:
        test_outputs.append(f"All {len(tests)} tests passed!")
    else:
        test_outputs.append(f"Ran {len(tests)} tests.\n{len(failed_tests)} of the {len(tests)} tests failed.")
        for test, fail in failed_tests.items():
            test_outputs.append([test, f"Test Failed, {fail}"])
    return [eval_outputs, test_outputs]

#run_file("exampleBSL.rkt")

js.window.run_code = run_code