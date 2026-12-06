from pathlib import Path
import sexpdata
from primitives import is_number
import math

mode = "isl"

# Utility
# sees if something is a Sexpdata symbol
def is_sym(x, name=None) -> bool:
    if not isinstance(x, sexpdata.Symbol):
        return False
    return True if name is None else x.value() == name

# Lexer, Parser, Cleaning Data
# Turns Sexpdata library items into normal python lists
def normalize(node):
    if isinstance(node, sexpdata.Brackets):
        return [normalize(item) for item in node.I]
    elif isinstance(node, list):
        return [normalize(item) for item in node]
    else:
        return node

# Debug
# print_logic : [List-of Exp] -> Void
# prints out the logic part of the code
def print_logic(logic):
    for exp in logic:
        print(repr(exp))
        print(len(exp))

# print_tests : [List-of Exp]  -> Void
# prints out the test part of the code
def print_tests(tests):
    for exp in tests:
        print(repr(exp))
        print()

        
# Given raw data, outputs cleaned and parsed data   
def clean_data(raw_code):
    clean_lines = [
        line for line in raw_code.splitlines()
        if not line.strip().startswith("#lang")
    ]
    clean_code = "\n".join(clean_lines)

    tests = []
    logic = []

    for exp in [normalize(exp) for exp in sexpdata.parse(clean_code)]:
        if is_sym(exp[0], 'check-expect'):
            tests.append(exp)
        else:
            logic.append(exp)

    # print_logic(logic)
    return [logic, tests]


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
def eval_exp(exp, env):
    if isinstance(exp, sexpdata.Symbol):
        val = exp.value()
        if val == "#t" or val == "#true":
            return True
        elif val == "#f" or val == "#false":
            return False
        try:
            res = env[val]
            if mode == "bsl" and (isinstance(res, Closure) or callable(res)):
                # raise ValueError(f"{val}: expected a function call, but there is no open parenthesis before this function")
                return ValueError(f"{val}: expected a function call, but there is no open parenthesis before this function")
            return res
        except KeyError:
            #raise ValueError(f"Unknown expression: {exp}")
            return ValueError(f"Unknown expression: {exp}")
    elif isinstance(exp, sexpdata.Quoted):
        return exp.x 
    elif is_number(exp) or isinstance(exp, (str, bool)):
        return exp
    elif isinstance(exp, list) and exp:
        first, *rest = exp
    
        if is_sym(first, 'require'):
            return None
        elif is_sym(first, 'quote'):
            return exp[1]

        elif is_sym(first, 'define-struct'):
            if len(exp) != 3 or not isinstance(exp[1], sexpdata.Symbol) or not isinstance(exp[2], list):
                #raise SyntaxError("define-struct: expected a structure name and a list of field names")
                return SyntaxError("define-struct: expected a structure name and a list of field names")

            struct_name = exp[1].value()
            field_names = [f.value() for f in exp[2]]

            def make_constructor(s_name, f_names):
                def constructor(*args):
                    if len(args) != len(f_names):
                        #raise ValueError(f"make-{s_name}: expects {len(f_names)} arguments, given {len(args)}")
                        return ValueError(f"make-{s_name}: expects {len(f_names)} arguments, given {len(args)}")

                    return StructInstance(s_name, dict(zip(f_names, args)))
                return constructor

            env[f"make-{struct_name}"] = make_constructor(struct_name, field_names)

            def make_predicate(s_name):
                def predicate(*args):
                    if len(args) != 1:
                        #raise KeyError(f"Expected 1 Arg, Recieved {len(args)}")
                        return KeyError(f"Expected 1 Arg, Recieved {len(args)}")
                    return isinstance(args[0], StructInstance) and args[0].type == s_name
                return predicate

            env[f"{struct_name}?"] = make_predicate(struct_name)

            def make_selectors(s_name, f_name):
                def selector(*args):
                    if len(args) != 1:
                        #raise KeyError(f"Expected 1 Arg, Recieved {len(args)}")
                        return KeyError(f"Expected 1 Arg, Recieved {len(args)}")
                    if not isinstance(args[0], StructInstance) or args[0].type != s_name:
                        #raise ValueError(f"{s_name}-{f_name}: expects a {s_name}, given {args[0]}")
                        return ValueError(f"{s_name}-{f_name}: expects a {s_name}, given {args[0]}")
                    return args[0].fields[f_name]
                return selector

            for field in field_names:
                env[f"{struct_name}-{field}"] = make_selectors(struct_name, field)

            return None

        elif is_sym(first, 'local'):
            if mode == "bsl":
                #raise ValueError("Local not supported in BSL") 
                return ValueError("Local not supported in BSL")
            if len(exp) != 3 or not isinstance(exp[1], list):
                #raise SyntaxError("Incorrect Local Syntax")
                return SyntaxError("Incorrect Local Syntax")
            local_env = env.copy()
            for definition in exp[1]:
                eval_exp(definition, local_env)
            return eval_exp(exp[2], local_env)

        elif is_sym(first, 'λ') or is_sym(first, 'lambda'):
            return Closure(exp[1], exp[2], env)
        
        elif is_sym(first, 'define'):
            if isinstance(exp[1], list) and len(exp) == 3:
                header = exp[1]
                func_name = header[0].value()
                func_args = [param.value() for param in header[1:]]
                body = exp[2]
                if mode == "bsl":
                    for arg in func_args:
                        if arg in env and (isinstance(env[arg], Closure) or callable(env[arg])):
                            #raise ValueError(f"{arg}: this name was defined previously and cannot be re-defined")
                            return ValueError(f"{arg}: this name was defined previously and cannot be re-defined")
                env[func_name] = Closure(func_args, body, env)
            elif isinstance(exp[1], sexpdata.Symbol) and len(exp) == 3:
                var_name = exp[1].value()
                env[var_name] = eval_exp(exp[2], env)
            else:
                #raise SyntaxError(f"define: invalid syntax in {exp}")
                return SyntaxError(f"define: invalid syntax in {exp}")

    
        elif is_sym(first, 'cond'):
            for branch in rest:
                question, answer = branch
                if is_sym(question, 'else') or eval_exp(question, env):
                    return eval_exp(answer, env)
            #raise ValueError(f"All Cond Branches False")
            return ValueError(f"All Cond Branches False")

        elif is_sym(first, 'if'):
            return eval_exp(exp[2], env) if eval_exp(exp[1], env) else eval_exp(exp[3], env)
        
        elif is_sym(first, 'and'):
            for arg in rest:
                val = eval_exp(arg, env)
                if not isinstance(val, bool):
                    #raise ValueError(f"and: expected a boolean, given {val}")
                    return ValueError(f"and: expected a boolean, given {val}")
                if not val:
                    return False
            return True

        elif is_sym(first, 'or'):
            for arg in rest:
                val = eval_exp(arg, env)
                if not isinstance(val, bool):
                    #raise ValueError(f"or: expected a boolean, given {val}")
                    return ValueError(f"or: expected a boolean, given {val}")
                if val:
                    return True
            return False
        else:
            if isinstance(first, sexpdata.Symbol):
                func_name = first.value()
                if func_name not in env:
                    #raise ValueError(f"{func_name}: This function has not been defined")
                    return ValueError(f"{func_name}: This function has not been defined")
                else:
                    func = env[func_name]
            else:
                if mode == "bsl":
                    raise ValueError(f"function call: expected a function after the open parenthesis, but found {first}")
                func = eval_exp(first, env)
            args = [eval_exp(arg, env) for arg in rest]
            return apply_func(func, args)
    else:
        #raise ValueError("Cannot evaluate empty list ()")
        return ValueError("Cannot evaluate empty list ()")

# applies either a primitive or user-defined function to a set of arguments
def apply_func(func, values):
    if is_number(func) or isinstance(func, (str, bool)):
        #raise ValueError(f"Requires Closure or Primitive, Given: {func}")
        return ValueError(f"Requires Closure or Primitive, Given: {func}")
    elif isinstance(func, Closure):
        if len(values) != len(func.args):
            #raise ValueError(f"Function needed: {len(func.args)}, Recieved: {len(values)}")
            return ValueError(f"Function needed: {len(func.args)}, Recieved: {len(values)}")
        else:
            local_env = func.env.copy()
            local_env.update(zip(func.args, values))
            return eval_exp(func.body, local_env)
    elif callable(func):
        return func(*values)
    else:
        #raise ValueError(f"Unknown expression: {func}")
        return ValueError(f"Unknown expression: {func}")



