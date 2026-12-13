"""Supply-chain KPI analytics on synthetic solar-equipment procurement data.
KPIs: OTIF, average lead time, inventory turns, stock-out rate, vendor scorecard."""
import sqlite3, random
random.seed(42)
VENDORS=["VendorA","VendorB","VendorC","VendorD"]
ITEMS=["Solar Panel 550W","Inverter 5kW","Battery 10kWh","Mounting Kit","Cable Set"]
def build_db():
    con=sqlite3.connect(":memory:"); c=con.cursor()
    c.execute("CREATE TABLE orders(id INTEGER, vendor TEXT, item TEXT, qty INT, promised_days INT, actual_days INT, delivered_qty INT, defects INT)")
    c.execute("CREATE TABLE inventory(item TEXT, avg_stock INT, annual_demand INT, stockout_days INT, total_days INT)")
    for i in range(400):
        promised=random.randint(5,15); actual=max(2,promised+random.randint(-2,6))
        qty=random.randint(10,200); delivered=qty if random.random()>0.12 else int(qty*random.uniform(0.7,0.98))
        c.execute("INSERT INTO orders VALUES(?,?,?,?,?,?,?,?)",(i,random.choice(VENDORS),random.choice(ITEMS),qty,promised,actual,delivered,random.randint(0,3)))
    for item in ITEMS:
        c.execute("INSERT INTO inventory VALUES(?,?,?,?,?)",(item,random.randint(200,900),random.randint(3000,12000),random.randint(0,20),365))
    con.commit(); return con
def otif(con):
    r=con.execute("SELECT AVG(CASE WHEN actual_days<=promised_days AND delivered_qty=qty THEN 1.0 ELSE 0 END) FROM orders").fetchone()[0]
    return round(r*100,1)
def avg_lead_time(con):
    return round(con.execute("SELECT AVG(actual_days) FROM orders").fetchone()[0],1)
def inventory_turns(con):
    return {i:round(d/s,2) for i,s,d in con.execute("SELECT item,avg_stock,annual_demand FROM inventory")}
def stockout_rate(con):
    return {i:round(sd/td*100,1) for i,sd,td in con.execute("SELECT item,stockout_days,total_days FROM inventory")}
def vendor_scorecard(con):
    rows=con.execute("""SELECT vendor, COUNT(*), AVG(actual_days-promised_days),
      AVG(CASE WHEN delivered_qty=qty THEN 1.0 ELSE 0 END), AVG(defects)
      FROM orders GROUP BY vendor ORDER BY vendor""").fetchall()
    return [{"vendor":v,"orders":n,"avg_delay_days":round(d,2),"fill_rate_pct":round(f*100,1),"avg_defects":round(x,2)} for v,n,d,f,x in rows]
if __name__=="__main__":
    con=build_db()
    print("OTIF %:",otif(con)); print("Avg lead time days:",avg_lead_time(con))
    print("Inventory turns:",inventory_turns(con)); print("Stock-out %:",stockout_rate(con))
    for r in vendor_scorecard(con): print(r)
