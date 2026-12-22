import unittest
from demo import ROWS, check, display

OK = [('v2',50,2)]
FULL = [('D',1,'red',60), ('D',2,'blue',40)]


class Order(unittest.TestCase):
    def test_split(self):
        self.assertEqual(check(ROWS + ROWS, OK), 'red -5，blue +5')

    def test_conflict(self):
        self.assertEqual(check(ROWS + [('D1',1,'red',36)], OK), '待核对')

    def test_version(self):
        for event in [('v2',30,1), ('v3',50,1)]:
            self.assertEqual(check(FULL,[event]),'待核对')
        self.assertEqual(check(FULL,[('v1',30,1)]),'已发齐')

    def test_revision(self):
        for n in [1,2,3]:
            self.assertEqual(check(FULL, OK+[('v2',30,n)]), '已发齐' if n==1 else '待核对')

    def test_bad_answer(self):
        self.assertTrue(display(ROWS,OK,'已发齐').startswith('拦截'))
        self.assertEqual(display(FULL,OK,'已发齐'),'已发齐')
