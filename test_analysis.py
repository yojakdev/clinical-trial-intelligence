import unittest
from analysis import connect,load,day

class Checks(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(day('2024-02-29'),'2024-02-29')
        for x in [None,'2021-04','2023-02-29']:
            self.assertIsNone(day(x))

    def test_edges(self):
        db=connect()
        for i,(post,end,expected) in enumerate([
            ('2021-01-01','2023-01-01',1),('2022-01-01','2023-01-01',1),
            ('2022-01-02','2023-01-01',0),('2020-12-31','2023-01-01',None),
            (None,'2021-12-31',None),(None,'2022-01-01',0)]):
            db.execute("INSERT INTO trials VALUES(?,'X','2021-01-01',?)",(i,end))
            if post:
                db.execute("INSERT INTO events VALUES(?,NULL,?)",(i,post))
            row=db.execute('SELECT * FROM detail WHERE nct=?',(i,)).fetchone()
            self.assertEqual(row['timely'],expected)
            self.assertEqual(row['paired'],0)

    def test_frozen_totals(self):
        db,audit=load()
        self.assertEqual(sum(audit.values()),6088)
        self.assertEqual(tuple(db.execute("SELECT * FROM summary WHERE class='ALL'").fetchone()),
                         ('ALL',4237,4213,292,6.93,1936,2273,366,68))
