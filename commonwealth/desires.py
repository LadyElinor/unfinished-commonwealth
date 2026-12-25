"""Supplemental proposal checks. Inputs come from protected, current records."""
from itertools import product
import sys


def renewal(prior, independent, reported, actual):
    return prior and independent and reported and actual


def assent(prior, steered, disclosed, alternatives, safe_exit, last, confirmed, wait):
    return (prior and disclosed and alternatives and safe_exit
            and (not steered or last + wait < confirmed))


def purpose(prior, current, chosen, proposed):
    return prior and current and chosen == proposed


def time_share(prior, agreed, before, after, floor):
    return prior and after >= floor and (after >= before or agreed)


def care(prior, safeguarded, remedy, reach, capacity):
    return prior and safeguarded and remedy and reach <= capacity


def all_pass(a, b, c, d, e):
    return all((a, b, c, d, e))


RULES = {'renewal': (renewal, 4, 0), 'assent': (assent, 5, 3),
         'purpose': (purpose, 2, 2), 'timeShare': (time_share, 2, 3),
         'care': (care, 3, 2), 'allPass': (all_pass, 5, 0)}


def check(name, *args):
    fn, flags, numbers = RULES[name]
    if (len(args) != flags + numbers or any(type(x) is not bool for x in args[:flags])
            or any(type(x) is not int or x < 0 for x in args[flags:])):
        raise ValueError('expected explicit flags and natural numbers')
    return fn(*args)


def cases():
    for name, (_, flags, numbers) in RULES.items():
        for bits in product((False, True), repeat=flags):
            for values in product(range(3), repeat=numbers):
                args = bits + values
                yield name, args, check(name, *args)


def main():
    lean = '--lean' in sys.argv
    if lean:
        print('import Commonwealth.Desires\nopen Desires')
    for name in RULES:
        rows = [(args, ok) for rule, args, ok in cases() if name == rule]
        if lean:
            for args, ok in rows:
                inputs = ' '.join(str(x).lower() for x in args)
                print(f'example : {name} {inputs} = {str(ok).lower()} := by decide')
        else:
            print(name, len(rows), 'pass', sum(ok for _, ok in rows))


if __name__ == '__main__':
    main()
