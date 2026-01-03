import re

def pass_strength_check(password):
    symbols = r"!@#$%^&*()-_=+?><,.'/|;:"
    password_score = 100
    missing_category_count = 4
    lower = password.lower()

    ALPHA_SEQ = (
        r"(?:abc|bcd|cde|def|efg|fgh|ghi|hij|ijk|jkl|klm|"
        r"lmn|mno|nop|opq|pqr|qrs|rst|stu|tuv|uvw|vwx|wxy|xyz)"
    )
    DIGIT_SEQ = r"(?:012|123|234|345|456|567|678|789|890)"
    KEYBOARD = r"(?:qwerty|asdf|zxcv)"
    COMMON_WORDS = r"\b(password|admin|welcome|letmein|qwerty|pass|secret)\b"

    # length check
    if 12 > len(password) >= 10:
        password_score -= 5
        print("- Password's length is between 10-11, strong, deducting 5 points!")
    elif 10 > len(password) >= 8:
        password_score -= 10
        print("- Password's length is between 8-9, average, deducting 10 points!")
    elif 8 > len(password) >= 6:
        password_score -= 25
        print("- Password's length is between 6-7, weak, deducting 25 points!")
    elif len(password) <= 5:
        password_score -= 50
        print("- Password's length is under 5, very weak, deducting 50 points!")
    else:
        print("- Password has 12+ length, good job! No deduction!")

    # uppercase/lowercase/digit/symbol check
    for char in password:
        if char.isupper():
            missing_category_count -= 1
            break
    for char in password:
        if char.islower():
            missing_category_count -= 1
            break
    for char in password:
        if char.isdigit():
            missing_category_count -= 1
            break
    for char in password:
        if char in symbols:
            missing_category_count -= 1
            break
    password_score -= missing_category_count * 10
    print(f"- uppercase/lowercase/digit/symbol checks - deducting (total) {missing_category_count*10} points!")

    # patterns with regex
    if re.search(r"(.)\1\1", password):
        password_score -= 20
        print("- Repeated characters (3x), deducting 20 points!")
    elif re.search(r"(.)\1", password):
        password_score -= 10
        print("- Repeated characters (2x), deducting 10 points!")

    if re.search(DIGIT_SEQ, lower) or re.search(ALPHA_SEQ, lower):
        password_score -= 15
        print("- Common patterns detected, deducting 15 points!")

    if re.search(KEYBOARD, lower):
        password_score -= 25
        print("- Keyboard patterns detected, deducting 25 points!")

    if re.search(COMMON_WORDS, password, re.IGNORECASE):
        password_score -= 30
        print("- Common words detected, deducting 30 points!")

    if re.fullmatch(r"^[A-Za-z]+[0-9]+$", password):
        password_score -= 10
        print("- Alpha-digit pattern detected, deducting 10 points!")

    if re.search(r"(.{2,})\1", password):
        password_score -= 25
        print("- Repeating pattern detected, deducting 25 points!")

    return password_score

def get_password_rating(score):
    score_rating = {
        "Very Strong": (90, float("inf")),
        "Strong": (75, 89),
        "Average": (60, 74),
        "Weak": (40, 59),
        "Very Weak": (0, 39),
        "Unacceptable": (float("-inf"), -1),
    }

    for rating, (low, high) in score_rating.items():
        if low <= score <= high:
            return rating