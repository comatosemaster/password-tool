import random
from random import shuffle

def gen_pass():
    pass_chars_list = []
    lower_case_letters = "abcdefghijklmnopqrstuvwxyz"
    upper_case_letters = lower_case_letters.upper()
    digits = "0123456789"
    symbols = r"!@#$%^&*()-_=+?><,.'/|;:"

    pass_chars_list.extend(random.choices(list(lower_case_letters), k=4))
    pass_chars_list.extend(random.choices(list(upper_case_letters), k=4))
    pass_chars_list.extend(random.choices(list(digits), k=4))
    pass_chars_list.extend(random.choices(list(symbols), k=4))

    shuffle(pass_chars_list)
    generated_password = "".join(pass_chars_list)
    return generated_password
