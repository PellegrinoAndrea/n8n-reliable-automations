"""Build offline test versions of the demo workflows: nodes that need credentials
are replaced by Code nodes that return realistic mock data; output nodes are removed."""
import json, sys, copy
OUT = sys.argv[1]
BASE = sys.argv[2]
def code(name, js, pos):
    return {"parameters": {"jsCode": js}, "id": name, "name": name,
            "type": "n8n-nodes-base.code", "typeVersion": 2, "position": pos}
def build(src, mocks, drop, start, wid):
    w = json.load(open(src))
    nodes = [n for n in w["nodes"] if n["name"] not in drop and n["type"] not in
             ("n8n-nodes-base.stickyNote", "n8n-nodes-base.errorTrigger", "n8n-nodes-base.scheduleTrigger")]
    for n in nodes:
        if n["name"] in mocks:
            nm = n["name"]; pos = n["position"]; n.clear(); n.update(code(mocks[nm][0], mocks[nm][1], pos))
    nodes = [n for n in nodes if "credentials" not in n]  # unmocked nodes needing credentials (e.g. the alert branch)
    names = {n["name"] for n in nodes}
    conn = {}
    for a, v in w["connections"].items():
        if a not in names: continue
        outs = [[c for c in branch if c["node"] in names] for branch in v["main"]]
        conn[a] = {"main": outs}
    nodes.insert(0, {"parameters": {}, "id": "t0", "name": "Test start", "type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "position": [-200, 0]})
    conn["Test start"] = {"main": [[{"node": start, "type": "main", "index": 0}]]}
    t = {"name": "TEST " + w["name"], "id": wid, "nodes": nodes, "connections": conn, "settings": {"executionOrder": "v1"}, "active": False}
    json.dump(t, open(f"{OUT}/{wid}.json", "w"), indent=1)

CLAUDE = lambda txt: "return $input.all().map(() => ({ json: { content: [{ type: 'text', text: " + json.dumps(txt) + " }] } }));"
# Demo 1: one valid hot lead, one cold lead, one invalid input
build(BASE + "/1-ai-lead-qualifier.json",
      {"New lead (webhook)": ("New lead (webhook)", "return [{json:{body:{name:'Anna',email:'anna@shop.com',message:'We need 3 automations this month, budget 2k'}}},{json:{body:{name:'Bob',email:'bob@x.com',message:'just looking'}}},{json:{body:{name:'Bad',email:'no-at-sign',message:''}}}];"),
       "AI score lead (Claude)": ("AI score lead (Claude)", "const s=[{score:9,reason:'clear budget',category:'hot'},{score:3,reason:'no need',category:'cold'}];return $input.all().map((it,i)=>({json:{content:[{type:'text',text:'Sure! '+JSON.stringify(s[i])}]}}));"),
       "Log to Google Sheets": ("Log to Google Sheets", "return $input.all();"),
       "Notify sales (Telegram)": ("Notify sales (Telegram)", "return $input.all().map(i=>({json:{sent:true,text:'HOT '+i.json.name}}));")},
      set(), "New lead (webhook)", "T1test000000001")
# Demo 2: one normal email, one spam, one where the AI returns broken JSON
build(BASE + "/2-ai-inbox-assistant.json",
      {"New email": ("New email", "return [{json:{id:'1',threadId:'a',From:'c@x.com',Subject:'Invoice 42',snippet:'Please find invoice'}},{json:{id:'2',threadId:'b',From:'s@spam.biz',Subject:'WIN',snippet:'free money'}},{json:{id:'3',threadId:'c',From:'d@y.com',Subject:'Hi',snippet:'question'}}];"),
       "Classify + draft (Claude)": ("Classify + draft (Claude)", "const t=['{\"category\":\"invoice\",\"urgent\":false,\"draft\":\"Thanks, received.\"}','{\"category\":\"spam\",\"urgent\":false,\"draft\":\"\"}','oops not json'];return $input.all().map((it,i)=>({json:{content:[{type:'text',text:t[i]}]}}));"),
       "Save reply as draft": ("Save reply as draft", "return $input.all();"),
       "Log to Sheets": ("Log to Sheets", "return $input.all();")},
      set(), "New email", "T2test000000001")
# Demo 3: normal page, then the same workflow on an empty page must FAIL
PAGE = '<article class="product_pod"><h3><a title="A Light in the Attic">A</a></h3><p class="price_color">£51.77</p></article><article class="product_pod"><h3><a title="Tipping the Velvet">T</a></h3><p class="price_color">£53.74</p></article>'
for wid, html in (("T3test000000001", PAGE), ("T3test000000002", "<html><body>New layout</body></html>")):
    build(BASE + "/3-scheduled-scraper.json",
          {"Fetch page": ("Fetch page", "return [{json:{data:" + json.dumps(html) + "}}];"),
           "Append to Sheets": ("Append to Sheets", "return $input.all();")},
          set(), "Fetch page", wid)
print("built")
