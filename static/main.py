import js
from primitives import create_global_env
import interpreter
from interpreter import clean_data, eval_exp, RacketRuntimeError
from racket_image import RacketImage


def run_code(raw_code):
    eval_outputs = []
    test_outputs = []
    errors = []
    image_result = None
    interpreter.running_animation = False

    try:
        logic, tests = clean_data(raw_code)
    except SyntaxError as e:
        errors.append(f"Syntax Error: {e}")
        return [eval_outputs, test_outputs, errors, image_result]

    env = create_global_env()

    try:
        for exp in logic:
            evaluated = eval_exp(exp, env)
            if evaluated is not None:
                if isinstance(evaluated, RacketImage):
                    eval_outputs.append({'type':'image', 'value':evaluated.to_data_url()})
                else:
                    eval_outputs.append({'type': 'text', 'value': str(evaluated)})

        failed_tests = {}
        for test in tests:
            if len(test.elements) == 3:
                actual = eval_exp(test.elements[1], env)
                expected = eval_exp(test.elements[2], env)
                if actual != expected:
                    failed_tests[f"Line {test.line}"] = f"Expected {expected}, Got {actual}"
            else:
                failed_tests[f"Line {test.line}"] = f"Expected 3 Arguments, Given {len(test.elements)}"

        if not failed_tests:
            test_outputs.append(f"All {len(tests)} tests passed!")
        else:
            test_outputs.append(f"Ran {len(tests)} tests. {len(failed_tests)} failed:")
            for loc, msg in failed_tests.items():
                test_outputs.append(f"[{loc}] {msg}")

    except RacketRuntimeError as e:
        errors.append(str(e))

    return [eval_outputs, test_outputs, errors, image_result, interpreter.running_animation]

js.run_code = run_code
