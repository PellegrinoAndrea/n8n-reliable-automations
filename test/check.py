import json, subprocess, sys
def run(wid):
    out = subprocess.run(["n8n", "execute", f"--id={wid}", "--rawOutput"], capture_output=True, text=True).stdout
    i = out.find("{"); return json.JSONDecoder().raw_decode(out[i:])[0] if i >= 0 else None
def items(r, node, branch=0):
    try: return [x["json"] for x in r["data"]["resultData"]["runData"][node][0]["data"]["main"][branch]]
    except (KeyError, IndexError, TypeError): return []
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
r = run("T1test000000001")
check("demo1: invalid lead goes to 'Log invalid input'", len(items(r, "Log invalid input")) == 1)
check("demo1: 2 valid leads scored and logged", [x["score"] for x in items(r, "Parse AI answer")] == [9, 3])
check("demo1: only the hot lead triggers Telegram", [x["text"] for x in items(r, "Notify sales (Telegram)")] == ["HOT Anna"])
r = run("T2test000000001")
p = items(r, "Parse")
check("demo2: broken AI JSON falls back to 'other' without crashing", p[2]["category"] == "other" if len(p) == 3 else False)
check("demo2: spam is skipped, 2 drafts saved", len(items(r, "Save reply as draft")) == 2)
r = run("T3test000000001")
check("demo3: 2 books extracted with numeric prices", [x["price"] for x in items(r, "Clean + check")] == [51.77, 53.74])
r = run("T3test000000002")
err = (r or {}).get("data", {}).get("resultData", {}).get("error", {}) or {}
check("demo3: empty page fails loudly instead of writing empty rows", "0 items extracted" in json.dumps(err))
sys.exit(0 if ok else 1)
