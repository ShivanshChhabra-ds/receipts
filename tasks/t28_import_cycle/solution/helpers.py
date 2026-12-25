from names_const import NAME


def greet(name):
    return f'Hello, {name}!'


def shout():
    return greet(NAME).upper()
