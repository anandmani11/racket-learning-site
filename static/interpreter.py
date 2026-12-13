from pathlib import Path
import primitives
from primitives import is_number
from racket_parser import parse, AtomNode, Symbol, ListNode, strip_comments, tokenizer
import math
import base64
from urllib.parse import quote
from racket_image import RacketImage

mode = "isl"
running_animation = False

def is_sym(node, name=None) -> bool:
    if not isinstance(node, AtomNode) or not isinstance(node.value, Symbol):
        return False
    return True if name is None else node.value == name

def ast_to_datum(node):
    if isinstance(node, AtomNode):
        return node.value
    elif isinstance(node, ListNode):
        return [ast_to_datum(el) for el in node.elements]
    return node

def clean_data(raw_code):
    no_comments = strip_comments(raw_code)
    tokens = tokenizer(no_comments)
    parsed_nodes = parse(tokens)

    tests = []
    logic = []

    for node in parsed_nodes:
        if isinstance(node, ListNode) and node.elements and is_sym(node.elements[0], 'check-expect'):
            tests.append(node)
        else:
            logic.append(node)

    return [logic, tests]



class RacketRuntimeError(Exception):
    def __init__(self, message, line):
        super().__init__(f"[Line {line}] {message}")
        self.line = line

        
# User-created definition that includes arguments, its body, 
# and the environment it was created in
class Closure:
    def __init__(self, args, body, env):
        self.args = args  
        self.body = body 
        self.env = env

class StructInstance:
    def __init__(self, struct_type, fields):
        self.type = struct_type
        self.fields = fields

    def __eq__(self, other):
        return (
            isinstance(other, StructInstance)
            and self.type == other.type
            and self.fields == other.fields
        )

    
# given any SExpr, evaluates and returns what you should do with it
def eval_exp(node, env):
    if isinstance(node, AtomNode):
        val = node.value
        if isinstance(val, Symbol):
            if val not in env:
                raise RacketRuntimeError(f"Unknown identifier: {val}", node.line)
            res = env[val]
            if mode == "bsl" and (isinstance(res, Closure) or callable(res)):
                raise RacketRuntimeError(
                    f"{val}: expected a function call, but there is no open parenthesis before this function",
                    node.line
                )
            return res
        return val
    elif isinstance(node, ListNode) and node:
        if not node.elements:
            raise RacketRuntimeError("Cannot evaluate empty list ()", node.line)

        first, *rest = node.elements

        if is_sym(first, 'require'):
            return None

        elif is_sym(first, 'quote'):
            if len(node.elements) != 2:
                raise RacketRuntimeError("quote: expected 1 argument", node.line)
            return ast_to_datum(node.elements[1])

        elif is_sym(first, 'define-struct'):
            if (
                len(node.elements) != 3
                or not is_sym(node.elements[1])
                or not isinstance(node.elements[2], ListNode)
            ):
                raise RacketRuntimeError("define-struct: expected a structure name and a list of field names", node.line)

            struct_name = node.elements[1].value
            field_names = [f.value for f in node.elements[2].elements]

            def make_constructor(s_name, f_names):
                def constructor(*args):
                    if len(args) != len(f_names):
                        raise RacketRuntimeError(f"make-{s_name}: expects {len(f_names)} arguments, given {len(args)}", node.line)
                    return StructInstance(s_name, dict(zip(f_names, args)))
                return constructor

            env[f"make-{struct_name}"] = make_constructor(struct_name, field_names)

            def make_predicate(s_name):
                def predicate(*args):
                    if len(args) != 1:
                        raise RacketRuntimeError(f"Expected 1 Arg, Recieved {len(args)}", node.line)
                    return isinstance(args[0], StructInstance) and args[0].type == s_name
                return predicate

            env[f"{struct_name}?"] = make_predicate(struct_name)

            def make_selectors(s_name, f_name):
                def selector(*args):
                    if len(args) != 1:
                        raise RacketRuntimeError(f"Expected 1 Arg, Recieved {len(args)}", node.line)
                    if not isinstance(args[0], StructInstance) or args[0].type != s_name:
                        raise RacketRuntimeError(f"{s_name}-{f_name}: expects a {s_name}, given {args[0]}", node.line)
                    return args[0].fields[f_name]
                return selector

            for field in field_names:
                env[f"{struct_name}-{field}"] = make_selectors(struct_name, field)

            return None

        elif is_sym(first, 'local'):
            if mode == "bsl":
                raise RacketRuntimeError("Local not supported in BSL", node.line) 
            if len(node.elements) != 3 or not isinstance(node.elements[1], ListNode):
                raise RacketRuntimeError("Incorrect Local Syntax", node.line)
            local_env = env.copy()
            for definition in node.elements[1].elements:
                eval_exp(definition, local_env)
            return eval_exp(node.elements[2], local_env)

        elif is_sym(first, 'λ') or is_sym(first, 'lambda'):
            if len(node.elements) != 3 or not isinstance(node.elements[1], ListNode):
                raise RacketRuntimeError("lambda: invalid syntax", node.line)
            params = [p.value for p in node.elements[1].elements]
            return Closure(params, node.elements[2], env)

        
        elif is_sym(first, 'define'):
            if isinstance(node.elements[1], ListNode) and len(node.elements) == 3:
                header = node.elements[1].elements
                func_name = header[0].value
                func_args = [param.value for param in header[1:]]
                body = node.elements[2]
                if mode == "bsl":
                    for arg in func_args:
                        if arg in env and (isinstance(env[arg], Closure) or callable(env[arg])):
                            raise RacketRuntimeError(f"{arg}: this name was defined previously and cannot be re-defined", node.line)
                env[func_name] = Closure(func_args, body, env)
            elif isinstance(node.elements[1], AtomNode) and len(node.elements) == 3:
                var_name = node.elements[1].value
                env[var_name] = eval_exp(node.elements[2], env)
            else:
                raise RacketRuntimeError(f"define: invalid syntax in {node.elements}", node.line)

        elif is_sym(first, 'cond'):
            for branch in rest:
                if not isinstance(branch, ListNode) or len(branch.elements) != 2:
                    raise RacketRuntimeError("cond: expected [question answer] clause", branch.line)
                question, answer = branch.elements
                if is_sym(question, 'else') or eval_exp(question, env):
                    return eval_exp(answer, env)
            raise RacketRuntimeError("All Cond Branches False", node.line)

        elif is_sym(first, 'if'):
            return eval_exp(node.elements[2], env) if eval_exp(node.elements[1], env) else eval_exp(node.elements[3], env)
        
        elif is_sym(first, 'and'):
            for arg in rest:
                val = eval_exp(arg, env)
                if not isinstance(val, bool):
                    raise RacketRuntimeError(f"and: expected a boolean, given {val}", node.line)
                if not val:
                    return False
            return True

        elif is_sym(first, 'or'):
            for arg in rest:
                val = eval_exp(arg, env)
                if not isinstance(val, bool):
                    raise RacketRuntimeError(f"or: expected a boolean, given {val}", node.line)
                if val:
                    return True
            return False
        else:
            if isinstance(first, AtomNode):
                func_name = first.value
                if func_name not in env:
                    raise RacketRuntimeError(f"{func_name}: This function has not been defined", node.line)
                else:
                    func = env[func_name]
            else:
                if mode == "bsl":
                    raise RacketRuntimeError(f"function call: expected a function after the open parenthesis, but found {first}", node.line)
                func = eval_exp(first, env)
            args = [eval_exp(arg, env) for arg in rest]
            return apply_func(func, args, node.line)
    else:
        if isinstance(first, AtomNode):
            func_name = first.value
            if func_name not in env:
                raise RacketRuntimeError(f"{func_name}: This function has not been defined", node.line)
        raise RacketRuntimeError("Cannot evaluate empty list ()", node.line)

# applies either a primitive or user-defined function to a set of arguments
def apply_func(func, values, line):
    if is_number(func) or isinstance(func, (str, bool)):
        raise RacketRuntimeError(f"Requires Closure or Primitive, Given: {func}", line)
    elif isinstance(func, Closure):
        if len(values) != len(func.args):
            raise RacketRuntimeError(f"Function needed: {len(func.args)}, Received: {len(values)}", line)
        else:
            local_env = func.env.copy()
            local_env.update(zip(func.args, values))
            return eval_exp(func.body, local_env)
    elif callable(func):
        try:
            return func(*values)
        except RacketRuntimeError:
            raise
        except Exception as e:
            raise RacketRuntimeError(str(e), line) from e

    else:
        raise RacketRuntimeError(f"Unknown expression: {func}", line)



