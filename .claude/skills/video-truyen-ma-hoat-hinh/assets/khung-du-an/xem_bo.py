"""Ảnh thử: mỗi bối cảnh một khung (không nhân vật) hoặc danh sách cảnh. argv: sets|scenes out i n, hoặc gio out 0 1 12.5,40"""
import json, sys, subprocess
mode, out, i, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
p = json.load(open(".build/plan.json", encoding="utf-8"))
if mode == "gio":
    ts = [float(x) for x in sys.argv[5].split(",")]
elif mode == "sets":
    ks = sorted(p["sets"])[i::n]
    p["scenes"] = [{"id": k, "start": a*8, "end": a*8+8, "set": k, "actors": [], "fx": [], "camera": {"preset": "static"}} for a, k in enumerate(ks)]
    p["duration"] = 8*len(ks); ts = [a*8+5.7 for a in range(len(ks))]
    print(out, ks)
else:
    al = [s for s in p["scenes"] if s["actors"]]; k = -(-len(al)//n); sc = al[i*k:(i+1)*k]; print([s["id"]+":"+s["set"] for s in sc]); ts = [round(s["start"] + (s["end"]-s["start"])*.7, 2) for s in sc]
q = f".build/tmp_{out}.json"; json.dump(p, open(q, "w", encoding="utf-8"), ensure_ascii=False)
r = subprocess.run([sys.executable, "-X", "utf8", "hv_tools.py", "stills", q, "--times", ",".join(map(str, ts)), "--out", f".build/{out}"], capture_output=True, text=True, encoding="utf-8")
print(r.stdout[-300:], r.stderr[-600:])
