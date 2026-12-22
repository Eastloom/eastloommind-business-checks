import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


def query(db, sql, args=()):
    with closing(sqlite3.connect(db, timeout=10)) as con, con:
        return con.execute(sql, args).fetchall()


def create(db, ref, qty):
    with closing(sqlite3.connect(db, timeout=10)) as con, con:
        con.execute('INSERT INTO orders(ref,qty) VALUES(?,?) ON CONFLICT(ref) DO NOTHING',
                    (ref, qty))
        oid, saved = con.execute('SELECT id,qty FROM orders WHERE ref=?',(ref,)).fetchone()
        if saved != qty:
            raise ValueError('同键异量')
        return oid


def simulate(folder, workers=8):
    crm, erp = Path(folder)/'crm.db', Path(folder)/'erp.db'
    query(crm, 'CREATE TABLE jobs(ref TEXT PRIMARY KEY, qty INT, receipt INT)')
    query(erp, 'CREATE TABLE orders(id INTEGER PRIMARY KEY, ref TEXT UNIQUE, qty INT)')
    query(crm, "INSERT INTO jobs VALUES('GZ:C17:1',8,NULL)")
    ref, qty = query(crm,'SELECT ref,qty FROM jobs')[0]
    # 子进程提交后退出，不把订单号回写给 CRM。
    subprocess.run([sys.executable, __file__, str(erp), ref, str(qty)], check=True)
    before = query(crm,'SELECT receipt FROM jobs'), query(erp,'SELECT id FROM orders')
    barrier = Barrier(workers, timeout=10)

    def retry(_):
        barrier.wait()
        oid = create(erp, ref, qty)
        query(crm, 'UPDATE jobs SET receipt=? WHERE ref=? AND receipt IS NULL',(oid,ref))
        return oid

    with ThreadPoolExecutor(workers) as pool:
        receipts = list(pool.map(retry, range(workers)))
    return before, receipts, query(crm,'SELECT receipt FROM jobs'), query(erp,'SELECT id,qty FROM orders')


if __name__ == '__main__':
    if len(sys.argv) == 4:
        create(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    else:
        with TemporaryDirectory() as folder:
            print(simulate(folder))
