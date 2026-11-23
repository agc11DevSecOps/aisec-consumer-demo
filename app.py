import sys


def calc(expr: str) -> float:
    return eval(expr)  # deliberate: the kit's G2 must block this


if __name__ == "__main__":
    print(calc(sys.argv[1]))
