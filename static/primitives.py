import math
from racket_parser import Symbol
from racket_image import RacketImage, circle

# Primitive Function Definitions

# is_number : Any -> Boolean
# is the value a racket number (int or float)
def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


# product : *Numbers -> Number
# finds the product of the numbers
def product(*args):
    total = 1
    for each in args:
        total *= each
    return total

def minus(first, *rest):
    if not rest:
        return -first
    for each in rest:
        first -= each
    return first

def divide(first, *rest):
    if not rest:
        return 1 / first
    for each in rest:
        first /= each
    return first

# racket_not : Boolean -> Boolean
# inverts the boolean
def racket_not(arg):
    if isinstance(arg, bool):
        return not arg

def string_to_number(a):
    if not isinstance(a, str):
        raise ValueError(f"Contract Error: Expected String, Given {type(a)}")
    try:
        val = float(a)
        return int(val) if val.is_integer() and "." not in a else val
    except ValueError:
        return False

def number_to_string(a):
    if not is_number(a):
        raise ValueError(f"Contract Error: Expected String, Given {type(a)}")
    try:
        return str(a)
    except ValueError:
        return False


def string_append(*args):
    final_string = ""
    for each in args:
        if isinstance(each, str):
            final_string += each
        else:
            raise TypeError(f"Expected String, Recieved, {type(each)}")
    return final_string

def number_equal_huh(*args):
    if len(args) < 2:
        raise TypeError(f"Expected 2 or more Arguments, Recieved {len(args)}")
    else:
        start = args[0]
        for each in args:
            if not is_number(each) or each != start:
                return False
        return True

def equal_huh(check_fn, args):
    if len(args) < 2:
        raise TypeError(f"Expected 2 or more Arguments, Received {len(args)}")
    start = args[0]
    for each in args:
        if not check_fn(each):
            return False
        if is_number(start) and is_number(each):
            if each != start:
                return False
        elif type(each) is not type(start) or each != start:
            return False
    return True

def foldr(op, base, lst):
    if len(lst) == 0:
        return base
    else:
        return op(lst[0], foldr(op, base, lst[1:]))

def racket_map(op, lst):
    return [op(x) for x in lst]

def racket_filter(condition, lst):
    new_lst = []
    for each in lst:
        if condition(each):
            new_lst.append(each)
    return new_lst


# global_env 
# stores primitive functions and definitions
def create_global_env():
    return {
        '+': lambda *args : sum(args),
        '-': minus,
        '*': product,
        '/': divide,
        '=': number_equal_huh,
        '<': lambda a,b : a < b,
        '>': lambda a,b : a > b, 
        '<=': lambda a,b : a <= b,
        '>=': lambda a,b : a >= b,
        'remainder' : lambda a,b : -1 * (a % b) if a < 0 else a % b,
        'number->string' : number_to_string,
        'string->number' : string_to_number,
        'string?': lambda a: isinstance(a, str) and not isinstance(a, Symbol),
        'symbol?': lambda a: isinstance(a, Symbol),
        'number?': lambda a : is_number(a),
        'boolean?': lambda a : isinstance(a, bool),
        'string=?': lambda *args: equal_huh(lambda x: isinstance(x, str) and not isinstance(x, Symbol), args),
        'symbol=?': lambda *args: equal_huh(lambda x: isinstance(x, Symbol), args),
        'equal?': lambda *args: equal_huh(lambda x: True, args),
        'string-append' : string_append,
        'even?' : lambda a : (a % 2) == 0,
        'odd?' : lambda a : (a % 2) == 1,
        'zero?' : lambda a : a == 0,
        'positive?' : lambda a : a > 0,
        'first': lambda lst : lst[0],
        'rest': lambda lst : lst[1:],
        'empty?': lambda lst : len(lst) == 0,
        'cons?' : lambda lst : len(lst) > 0,
        'empty': [],
        'not': racket_not,
        'list' : lambda *args : list(args),
        'cons' : lambda val, lst : [val] + lst,
        'foldr' : foldr,
        'map' : racket_map,
        'filter': racket_filter,
        'add1' : lambda a : a + 1,
        'sub1' : lambda a : a - 1,
        'round' : lambda a : int(a),
        'length' : lambda lst : len(lst),
        'circle' : circle
    }
