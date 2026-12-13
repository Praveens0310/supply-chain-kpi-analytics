from kpis import *
con=build_db()
def test_otif_range(): assert 0<=otif(con)<=100
def test_lead_time_positive(): assert avg_lead_time(con)>0
def test_turns_all_items(): assert len(inventory_turns(con))==5
def test_stockout_range(): assert all(0<=v<=100 for v in stockout_rate(con).values())
def test_scorecard_vendors(): assert len(vendor_scorecard(con))==4
def test_fill_rate_range(): assert all(0<=r["fill_rate_pct"]<=100 for r in vendor_scorecard(con))
if __name__=="__main__":
    for n,f in sorted(globals().items()):
        if n.startswith("test_"): f(); print("PASS",n)
