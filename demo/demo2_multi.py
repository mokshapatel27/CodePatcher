import hashlib


def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def calculate(expression):
    result = eval(expression)
    return result
