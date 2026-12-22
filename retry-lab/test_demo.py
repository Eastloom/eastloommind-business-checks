import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from demo import simulate, create, query


class Retry(unittest.TestCase):
    def test_restart_and_race(self):
        with TemporaryDirectory() as d:
            before, ids, crm, erp = simulate(d)
            self.assertEqual(before, ([(None,)],[(1,)]))
            self.assertEqual(ids, [1]*8)
            self.assertEqual(crm, [(1,)])
            self.assertEqual(erp, [(1,8)])

    def test_conflict(self):
        with TemporaryDirectory() as d:
            simulate(d,2)
            db = Path(d)/'erp.db'
            with self.assertRaises(ValueError):
                create(db,'GZ:C17:1',9)
            create(db,'GZ:C18:1',8)
            self.assertEqual(query(db,'SELECT qty FROM orders ORDER BY id'),[(8,),(8,)])
