import argparse


def build_parser():
    p = argparse.ArgumentParser(prog='sum')
    p.add_argument('numbers', nargs='+')
    p.add_argument('--scale', default=1)
    return p


def main(argv):
    a = build_parser().parse_args(argv)
    return sum(a.numbers) * a.scale
