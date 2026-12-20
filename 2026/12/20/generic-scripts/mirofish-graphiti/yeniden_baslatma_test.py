"""1. adim: isi baslatir, kimligini yazar. 2. adim (arguman: grafik toplu_is): sonucu bekler, siler."""
import sys
sys.path.insert(0, "/app/backend")
from app.services.graph_builder import BatchSubmission, GraphBuilderService
b = GraphBuilderService()
if len(sys.argv) == 1:
    g = b.create_graph("Yeniden")
    s = b.add_text_batches(g, [f"Ayse Demir Modfex kayit {i}." for i in range(4)])
    print("KIMLIK", g, s.batch_id)
else:
    g, batch = sys.argv[1:]
    try:
        n = len(b._wait_for_batch(BatchSubmission(batch, "", [], 4), timeout=60))
        d = b.get_graph_data(g)
        ep = {e for x in d["edges"] for e in x["episodes"]}
        print("YENIDEN BASLATMA:", "GECTI" if (n, d["node_count"], len(ep)) == (4, 2, 4) else "BASARISIZ", n, d["node_count"], d["edge_count"], len(ep))
    finally:
        b.delete_graph(g)
