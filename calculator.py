import math
OPERATORS = {
    '+': (1, lambda a, b: a + b),
    '-': (1, lambda a, b: a - b),
    '*': (2, lambda a, b: a * b),
    '/': (2, lambda a, b: a / b if b != 0 else float('inf')),
    '^': (3, lambda a, b: a ** b)
}
FUNCTIONS = {
    'sqrt': math.sqrt,
    'abs': abs,
    'sin': math.sin,
    'cos': math.cos,
    'log': math.log10,
    'round': round
}
VARIABLES = {
    'pi': math.pi,
    'e': math.e,
    'ans': 0.0
}


def parts(expr):
    """Разбор на части(токены)"""
    expr = expr.replace(',', '.').replace(' ', '')
    tokens = []
    i = 0
    while i < len(expr):
        char = expr[i]
        
        #число целые и дробные
        if char.isdigit() or char == '.':
            num_str = ''
            while i < len(expr) and (expr[i].isdigit() or expr[i] == '.'):
                num_str += expr[i]
                i += 1
            tokens.append(num_str)
            continue

        #назвиние функции
        elif char.isalpha():
            func_str = ''
            while i < len(expr) and expr[i].isalpha():
                func_str += expr[i]
                i += 1
            if tokens and (tokens[-1].replace('.', '', 1).isdigit() or tokens[-1] == ')'):
                tokens.append('*')
            tokens.append(func_str)
            continue

        #операторы и скобки
        elif char in OPERATORS or char in '()':
            if char == '-' and (not tokens or tokens[-1] in OPERATORS or tokens[-1] == '('):
                tokens.append('0')
            elif char == '(' and tokens and (tokens[-1].replace('.', '', 1).isdigit() or tokens[-1] == ')'):
                tokens.append('*')
            tokens.append(char)
            i += 1

        #от мусора
        else:
            raise ValueError(f"Неизвестный символ: {char}")
    return tokens

def to_rpn(tokens):
    """ОбратнаяПольскаяЗапись/ReversePolishNotation"""
    output = []
    stack = []
    
    for token in tokens:
        #проверки
        if token.replace('.', '', 1).isdigit():
            output.append(float(token))
            
        elif token in FUNCTIONS:
            stack.append(token)
            
        elif token in VARIABLES:
            output.append(VARIABLES[token])
            
        elif token.isalpha():
            raise ValueError(f"Неизвестная переменная или функция: {token}")
            
        elif token in OPERATORS:
            while (stack and stack[-1] in OPERATORS and
                   ((token != '^' and OPERATORS[stack[-1]][0] >= OPERATORS[token][0]) or
                    (token == '^' and OPERATORS[stack[-1]][0] > OPERATORS[token][0]))):
                output.append(stack.pop())
            stack.append(token)

            
        elif token == '(':
            stack.append(token)
            
        elif token == ')':
            while stack and stack[-1] != '(':
                output.append(stack.pop())
            if not stack:
                raise ValueError("Ошибка в скобках!")
            stack.pop()
            if stack and stack[-1] in FUNCTIONS:
                output.append(stack.pop())
                
    while stack:
        if stack[-1] == '(':
            raise ValueError("Ошибка в скобках!")
        output.append(stack.pop())
        
    return output

def calculate_rpn(rpn):
    """Вычисление результата"""
    stack = []
    
    for token in rpn:
        if isinstance(token, (int, float, complex)):
            stack.append(token)

        elif token in FUNCTIONS:
            if not stack:
                raise ValueError("Не хватает аргумента для функции!")
            a = stack.pop()
            stack.append(FUNCTIONS[token](a))
        elif token in OPERATORS:
            if len(stack) < 2:
                raise ValueError("Ошибка в синтаксисе выражения!")
            b = stack.pop()
            a = stack.pop()
            res = OPERATORS[token][1](a, b)
            if res == float('inf'):
                raise ZeroDivisionError("Деление на ноль!")
            stack.append(res)
            
    return stack[0]

def solve_equation(equation):
    """Решает линейные уравнения с 'x' внутри через подстановку 1j"""
    left, right = equation.split('=', 1)
    # Переносим всё в левую часть: (left) - (right) = 0
    expr = f"({left}) - ({right})"
    
    #временная x = 1j (мнимая единица)
    old_x = VARIABLES.get('x')
    VARIABLES['x'] = 1j
    
    try:
        tokens = parts(expr)
        rpn = to_rpn(tokens)
        res = calculate_rpn(rpn)
    finally:
        #возврат старого значение x или удаление временного
        if old_x is not None:
            VARIABLES['x'] = old_x
        else:
            VARIABLES.pop('x', None)

    # res имеет вид: свободный_член + коэффициент_при_x * 1j
    k = res.imag  # коэффициент при x
    c = res.real  # свободное число
    
    if k == 0:
        return "Бесконечно много решений" if c == 0 else "Нет решений"

    #округление
    x_val = round(-c / k, 10)
    VARIABLES['x'] = x_val
    VARIABLES['ans'] = x_val
    return x_val

def solve(expression):
    """Итоговая функция"""
    if '=' in expression:
        left, right = expression.split('=', 1)
        #уравнение с x (и это не присваивание 'x = 2 + 2')
        if 'x' in right.lower() or ('x' in left.lower() and left.strip().lower() != 'x'):
            return solve_equation(expression)

            
        var_name = left.strip()
        if not var_name.isalpha() or var_name in FUNCTIONS:
            raise ValueError("Некорректное имя переменной!")
        expression = right
    else:
        var_name = None
        
    tokens = parts(expression)
    rpn = to_rpn(tokens)
    result = calculate_rpn(rpn)

    VARIABLES['ans'] = result
    if var_name:
        VARIABLES[var_name] = result
    return result

#Зацикленный запуск
print("Калькулятор запущен! Введите выражение (или 'выход', 'quit', 'exit' для завершения):")
while True:
    user_expr = input(">>> ")
    
    #для выхода
    if user_expr.strip().lower() in ("выход", "exit", "quit"):
        print("Работа завершена.")
        break
        
    #пропуск пустых строк
    if not user_expr.strip():
        continue
        
    try:
        answer = solve(user_expr)
        #округление при x.0
        if isinstance(answer, float) and answer.is_integer():
            answer = int(answer)
        #красявости
        if '=' in user_expr:
            left_side = user_expr.split('=', 1)[0].strip()
            #если решали уравнение с x внутри — пишем x = ответ
            if 'x' in user_expr.lower() and left_side.lower() != 'x':
                print(f"x = {answer}")
            else:
                print(f"{left_side} = {answer}")
        else:
            print(f"Ответ: {answer}")

            
    except ZeroDivisionError:
        print("Ошибка: на ноль делить нельзя!")
    except Exception as e:
        print(f"Ошибка в записи: {e}")


# /\_/\  
#( o.о )
# > ^ < котек от грусти