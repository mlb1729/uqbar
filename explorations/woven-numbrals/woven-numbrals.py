# Starter script for the exploration woven-numbrals.
# Open a session with it from the top of the clone:  bin/jam woven-numbrals

from seqtab import *

from plusf import FIRST_RULES, plus_f, scale


def addition_table(name, factor):
    """Table of n +_f k, origin 0, with f(z) = factor * z."""
    f = scale(factor)
    return Table(lambda n, k, f=f: plus_f(n, k, f), name=name)


xor_table = addition_table("xor", 0)
ior_table = addition_table("ior", 1)
sum_table = addition_table("sum", 2)
shift2_table = addition_table("shift2", 4)
shift3_table = addition_table("shift3", 8)

# name -> table, in the same order as FIRST_RULES.
TABLES = {
    "xor": xor_table,
    "ior": ior_table,
    "sum": sum_table,
    "shift2": shift2_table,
    "shift3": shift3_table,
}
