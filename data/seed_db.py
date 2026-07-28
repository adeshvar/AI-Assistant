"""Create the demo SQLite analytics DB the SQL agent queries."""
import sqlite3, random, datetime, pathlib
random.seed(7)
db = pathlib.Path(__file__).parent / "demo.db"
con = sqlite3.connect(db)
con.execute("DROP TABLE IF EXISTS orders")
con.execute("""CREATE TABLE orders(
  order_id TEXT PRIMARY KEY, customer_id TEXT, order_date TEXT, category TEXT,
  order_value REAL, promised_days INT, actual_days INT, review_score INT)""")
cats = ["electronics","home","apparel","beauty","sports"]
rows = []
for i in range(5000):
    d = datetime.date(2025,1,1) + datetime.timedelta(days=random.randint(0,364))
    p = random.choice([2,3,5]); a = p + max(0,int(random.gauss(0.6,1.4)))
    rows.append((f"O{i:06d}", f"C{random.randint(0,900):05d}", d.isoformat(),
                 random.choice(cats), round(random.lognormvariate(3.5,0.7),2),
                 p, a, max(1,min(5,round(random.gauss(4.2,0.7)-0.3*(a-p))))))
con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)", rows)
con.commit(); con.close()
print(f"seeded {len(rows)} rows -> {db}")
