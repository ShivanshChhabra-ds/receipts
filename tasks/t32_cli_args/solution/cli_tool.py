import argparse


def build_parser():
    p = argparse.ArgumentParser(prog='sum')
    p.add_argument('numbers', nargs='+', type=float)
    p.add_argument('--scale', default=1, type=float)
    return p


def main(argv):
    a = build_parser().parse_args(argv)
    return sum(a.numbers) * a.scale
