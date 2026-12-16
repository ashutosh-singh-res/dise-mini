def coin_machine(x):
    if x < 10:
        return 0
    elif x < 100:
        return 1
    elif x % 1000 == 0:
        return 1
    else:
        return 0


def coin_property(y):
    return y == 1