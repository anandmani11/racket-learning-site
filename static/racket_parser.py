from pathlib import Path
from dataclasses import dataclass

@dataclass
class AtomNode:
    value: object  
    line: int

@dataclass
class ListNode:
    elements: list 
    line: int      

def strip_comments(raw_code: str) -> str:
    result = []
    in_string = False
    in_comment = False
    in_block_comment = False
    in_comment_function = False
    i = 0

    while i < len(raw_code):
        char = raw_code[i]
        if in_string:
            # single \ denoted as \\
            if char == "\\":
                result.append(char)
                result.append(raw_code[i+1])
                i += 2
                continue
            # if end of string 
            elif char == '"':
                result.append(char)
                in_string = False
                i += 1
                continue
            else:
                # sring
                result.append(char)
                i += 1
                continue
        else:
            if in_block_comment:
                if char == "|" and i + 1 < len(raw_code) and raw_code[i + 1] == "#":
                    in_block_comment = False
                    i += 2
                else:
                    if char == "\n":
                        result.append(char)
                    i += 1
                continue
            elif in_comment_function:
                if char == "\n":
                    result.append(char)

                if comment_in_string:
                    if char == "\\" and i + 1 < len(raw_code):
                        i += 2
                        continue
                    elif char == '"':
                        comment_in_string = False
                        if comment_function_layer == 0:
                            in_comment_function = False
                    i += 1
                    continue

                if char == '"':
                    comment_in_string = True
                    saw_atom = True
                elif char in "([":
                    comment_function_layer += 1
                elif char in ")]":
                    comment_function_layer -= 1
                    if comment_function_layer <= 0:
                        in_comment_function = False
                elif char in ("\n", "\t", "\r", " "):
                    if comment_function_layer == 0 and saw_atom:
                        in_comment_function = False
                else:
                    if comment_function_layer == 0:
                        saw_atom = True
                i += 1 
                continue
            elif in_comment:
                if char == "\n":
                    in_comment = False
                    result.append(char)
                i += 1
                continue
            elif char == "#" and i + 1 < len(raw_code) and raw_code[i + 1] == ";":
                comment_function_layer = 0
                in_comment_function = True
                i += 2
                continue

            elif char == "#" and i + 1 < len(raw_code) and raw_code[i + 1] == "|":
                in_block_comment = True
                i += 2
                continue
            elif char == ";" or raw_code[i:].startswith("#lang"):
                in_comment = True
                i += 1
                continue
            elif char == '"':
                in_string = True
                result.append(char)
                i += 1
                continue
            else:
                result.append(char)
                i += 1
                continue
    return "".join(result)


# raw_code = Path("exampleBSL.rkt").read_text(encoding="utf-8")
# print(strip_comments(raw_code))

DELIMITERS = set('()[]{}"\'`,;|\\')

def tokenizer(raw_code: str) -> str:
    result = []
    in_string = False
    i = 0
    line = 1
    exp_so_far = ""

    while i < len(raw_code):
        char = raw_code[i]
        if in_string:
            if char == "\\" and i + 1 < len(raw_code):
                string_so_far += char
                string_so_far += raw_code[i + 1]
                i += 2
                continue
            if char == '"':
                in_string = False
                string_so_far += '"'
                result.append((string_so_far, starting_line))
                i += 1
                continue
            elif char == "\n":
                line += 1
                string_so_far += "\n"
                i += 1
                continue
            else:
                string_so_far += char
                i += 1
                continue
        elif char in ("\n", "\t", "\r", " "):
            if exp_so_far:
                result.append((exp_so_far, line))
                exp_so_far = ""
            if char == "\n":
                line += 1
            i += 1
            continue

        elif char == '"':
            if exp_so_far:
                result.append((exp_so_far, line))
                exp_so_far = ""
            in_string = True
            starting_line = line
            string_so_far = '"'
            i += 1
            continue

        elif char in DELIMITERS:
            if exp_so_far:
                result.append((exp_so_far, line))
                exp_so_far = ""
            result.append((char, line))
            i += 1
            continue

        else:
            exp_so_far += char
            i += 1
            continue      
    if exp_so_far:
        result.append((exp_so_far, line))
    return result

class Symbol(str):
    pass

def parse_atom(token: str):
    if token in ("#true", "#t"):
        return True
    if token in ("#false", "#f"):
        return False
    if len(token) >= 2 and token.startswith('"') and token.endswith('"'):
        return token[1:-1]
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        pass
    return Symbol(token)

def parse(tokenized_code: list) -> list:
    root = []
    stack = [root]
    paren_stack = []
    # Store the line number of each pending quote so ['quote', x] gets the quote's line!
    quote_stack = [[]]

    def attach(node):
        while quote_stack[-1]:
            q_line = quote_stack[-1].pop()
            node = ListNode([AtomNode(Symbol("quote"), q_line), node], q_line)
        stack[-1].append(node)

    for token, line in tokenized_code:
        if token == "'":
            quote_stack[-1].append(line)

        elif token in ("(", "["):
            stack.append([])
            paren_stack.append((token, line))
            quote_stack.append([])

        elif token in (")", "]"):
            if not paren_stack:
                raise SyntaxError(f"Unexpected '{token}' on line {line}")
            if quote_stack[-1]:
                raise SyntaxError(f"Trailing quote before '{token}' on line {line}")
            open_paren, open_line = paren_stack.pop()
            if (open_paren == "(" and token != ")") or (open_paren == "[" and token != "]"):
                raise SyntaxError(f"Mismatched '{open_paren}' (line {open_line}) and '{token}' (line {line})")
            completed_elements = stack.pop()
            quote_stack.pop()
            # Wrap the completed list in a ListNode using open_line!
            attach(ListNode(completed_elements, open_line))

        else:
            attach(AtomNode(parse_atom(token), line))

    if quote_stack[-1]:
        raise SyntaxError(f"Trailing quote on line {quote_stack[-1][-1]}")
    if paren_stack:
        open_paren, open_line = paren_stack[-1]
        raise SyntaxError(f"Unclosed '{open_paren}' from line {open_line}")

    return root


