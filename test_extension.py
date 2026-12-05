import random
import unittest
from algorithms import myers_script
from extension import *


class ExtensionTests(unittest.TestCase):
    def check(self, a, b):
        d, operations = extended_myers(a, b)
        self.assertEqual(d, myers_script(a, b)[0])
        self.assertEqual(rebuild(operations), (list(a), list(b)))
        self.assertLessEqual(extended_cost(operations), d)
        return [x for x in operations if isinstance(x, Move)]

    def test_move(self):
        self.assertEqual(self.check('abCDEF', 'CDEFab'), [Move(0, 4, ('a', 'b'))])

    def test_single(self):
        self.assertFalse(self.check('aBCDE', 'BCDEa'))

    def test_lines(self):
        a = ['def f():\n', '    return 1\n', 'x=1\n', 'y=2\n', 'z=3\n']
        self.assertEqual(len(self.check(a, a[2:] + a[:2])), 1)

    def test_edges(self):
        for a,b in [('', ''), ('abc',''), ('','abc'), ('abc','abc'), ('abc','xyz'), ('abCDEF','CDEFax'), ([[],[1],2,3,4],[2,3,4,[],[1]])]:
            self.check(a,b)

    def test_duplicates(self):
        blocks = [Block('-',0,0,('a','b')), Block('-',2,0,('a','b')), Block('+',4,5,('a','b'))]
        result = detect_moves(blocks)
        self.assertEqual(sum(isinstance(x,Move) for x in result),1)

    def test_collision(self):
        class Token:
            def __init__(self, value): self.value = value
            def __hash__(self): return 1
            def __eq__(self, other): return isinstance(other, Token) and self.value == other.value
        a,b = Token(1),Token(2)
        self.assertFalse(self.check([a,a,3,4,5],[3,4,5,b,b]))

    def test_random(self):
        rng = random.Random(7)
        for _ in range(500):
            a = [rng.randrange(5) for _ in range(rng.randrange(20))]
            b = [rng.randrange(5) for _ in range(rng.randrange(20))]
            self.check(a,b)

if __name__ == '__main__': unittest.main()
