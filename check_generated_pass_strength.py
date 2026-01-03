from password_strength_checker import pass_strength_check
from strong_password_generator import gen_pass
from password_strength_checker import get_password_rating

test_passwords = [
    # UNACCEPTABLE
    "12345",                 # very short, digits only
    "password",              # dictionary word only
    "aaaaaa",                # repeats, short
    "abc123",                # sequence + predictable structure
    "qwerty",                # keyboard pattern

    # VERY WEAK
    "pass123",               # common word + digits
    "welcome1",              # dictionary + digit
    "abcdefg",               # alpha sequence
    "111222",                # heavy repeats
    "Password",              # common word, only letters

    # WEAK
    "Password1",             # predictable structure
    "Admin123",              # dictionary + digits
    "abcXYZ12",              # sequence + mixed case
    "hello123!",             # common word + digit + symbol
    "Aa1Aa1",                # repeating structure

    # AVERAGE
    "Abc12!xy",              # short but mixed
    "Xy9!bC2@",               # decent variety, shorter length
    "Qw3$eR7t",               # partial keyboard influence

    # STRONG
    "A9x!Q2b@M7#",            # good length, good entropy
    "G7!mQx2@B9L#",           # very strong, random-looking
]

counter = 50
seq = 1

# for num, pwd in enumerate(test_passwords, 1):
#     print(f"{num}. Password under check:   ===  {pwd}  ===\n")
#     print("Checking the password...\n")
#     score = pass_strength_check(pwd)
#     rating = get_password_rating(score)
#
#     print(f"\nScore:      {score}")
#     print(f"Rating:     {rating}")
#     print("==========================\n")

while True:
    password = gen_pass()
    print(f"{seq}. Password under check:   ===  {password}  ===\n")
    print("Checking the password...\n")
    score = pass_strength_check(password)
    rating = get_password_rating(score)

    print(f"\nScore:      {score}")
    print(f"Rating:     {rating}")
    print("==========================\n")
    counter -= 1
    seq += 1
    if counter == 0:
        break