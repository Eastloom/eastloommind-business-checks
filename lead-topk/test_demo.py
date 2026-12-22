import unittest
from demo import data, measure


class Ranking(unittest.TestCase):
    def test_total(self):
        self.assertEqual(measure(data(),'A',30), (18,12,2,60,90))

    def test_equal_capacity(self):
        self.assertEqual(measure(data(),'A',15), (11,4,9,73.3,55))
        self.assertEqual(measure(data(),'B',15), (13,2,7,86.7,65))

    def test_invalid(self):
        for key, value in [('id','L002'),('A','2'),('target','?')]:
            rows = data()
            rows[0][key] = value
            with self.assertRaises(ValueError):
                measure(rows,'A',15)

    def test_no_padding(self):
        with self.assertRaises(ValueError):
            measure(data(),'B',30)

    def test_last_slot_is_target(self):
        self.assertEqual(measure(data(),'B',13), (13,0,7,100,65))
