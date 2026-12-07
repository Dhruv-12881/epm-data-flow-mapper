"""Structural self-check for an epm-data-flow-mapper output (markdown).
Usage: python3 check_output.py <output.md> "<comma-separated dimensions>" [--skeleton] [--json out.json]
Mermaid rendering is checked only if the mermaid CLI (mmdc) is installed; otherwise that check is skipped.
"""
import re, sys, subprocess, tempfile, os, json, shutil

path, dims = sys.argv[1], [d.strip() for d in sys.argv[2].split(",")]
text = open(path).read()
results = []

def add(name, passed, evidence):
    results.append({"text": name, "passed": bool(passed), "evidence": evidence})

# 1. Mermaid renders
blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
errs = []
have_mmdc = shutil.which("mmdc") is not None
for i, b in enumerate(blocks if have_mmdc else []):
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "d.mmd"); open(src, "w").write(b)
        cfg = os.path.join(td, "p.json"); open(cfg, "w").write('{"args":["--no-sandbox"]}')
        r = subprocess.run(["mmdc", "-i", src, "-o", os.path.join(td, "d.svg"), "-p", cfg],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errs.append(f"diagram {i+1}: {(r.stderr or r.stdout).strip().splitlines()[-1][:200]}")
add("mermaid-renders", blocks and not errs,
    f"{len(blocks)} diagram(s); errors: {errs or 'none'}" + ("" if have_mmdc else " (mmdc not installed: render not tested)"))

# 2. Node limit: count distinct stage node ids (exclude subgraph ids and gap nodes)
over = []
for i, b in enumerate(blocks):
    sub_ids = set(re.findall(r"^\s*subgraph\s+([A-Za-z0-9_]+)", b, re.M))
    ids = set(re.findall(r"(?:^|\s|>|-|&)([A-Za-z][A-Za-z0-9_]*)\s*(?:\[|\(|\{|>)", b, re.M))
    ids -= sub_ids
    ids = {x for x in ids if x not in ("flowchart", "graph", "subgraph", "classDef", "class", "style", "direction", "end")}
    stage = {x for x in ids if not x.upper().startswith(("GAP", "G_", "WARN"))}
    edges = 0
    for line in b.splitlines():
        segs = re.split(r"-\.->|-->|==>", re.sub(r"\|[^|]*\|", "", line))
        if len(segs) > 1:
            n = [len(x.split("&")) for x in segs]
            edges += sum(n[k] * n[k + 1] for k in range(len(n) - 1))
    if len(stage) > 12:
        over.append(f"diagram {i+1}: {len(stage)} nodes")
    if stage and edges > 1.6 * len(stage) + 1:
        over.append(f"diagram {i+1}: {edges} edges for {len(stage)} nodes")
add("diagram-readable", blocks and not over, over or "all diagrams <= 12 stage nodes")

# 3. Grain matrix columns
gm = re.search(r"(?m)^#+[^\n]*grain[^\n]*\n(.*?)(?=\n#+ )", text, re.S | re.I)
if gm:
    header = next((l for l in gm.group(1).splitlines() if l.strip().startswith("|")), "")
    missing = [d for d in dims if d.lower() not in header.lower()]
    add("grain-matrix-complete", not missing, f"missing columns: {missing or 'none'}")
else:
    add("grain-matrix-complete", False, "no grain matrix section found")

# 4. Every ledger stage has a grain row
def stage_ids(section_regex):
    m = re.search(section_regex, text, re.S | re.I)
    if not m: return None
    ids = []
    for l in m.group(1).splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.strip().startswith("|") and c and re.match(r"^\d", c[0]):
            ids.append(c[0])
    return ids
led = stage_ids(r"(?m)^#+[^\n]*ledger[^\n]*\n(.*?)(?=\n#+ )")
grn = stage_ids(r"(?m)^#+[^\n]*grain[^\n]*\n(.*?)(?=\n#+ )")
if led is not None and grn is not None:
    missing = [x for x in led if x not in grn]
    add("grain-row-per-stage", not missing, f"ledger stages without grain row: {missing or 'none'}")
else:
    add("grain-row-per-stage", False, "ledger or grain section missing")

# 4a. Numbering consistent and in flow order
if led:
    nums = [float(re.match(r"\d+", x).group()) for x in led]
    in_order = all(nums[k] <= nums[k + 1] for k in range(len(nums) - 1))
    diag_nums = set()
    for b in blocks:
        for lab in re.findall(r"[\[\(\{]+\s*(\d+[a-z]?)\s", b):
            diag_nums.add(lab)
        for lab in re.findall(r"\|\s*(\d+[a-z]?)\s", b):
            diag_nums.add(lab)
    led_set = set()
    for x in led:
        led_set.add(x)
        m = re.match(r"(\d+)-(\d+)", x)
        if m:
            led_set |= {str(k) for k in range(int(m.group(1)), int(m.group(2)) + 1)}
    stray = sorted(diag_nums - led_set)
    # backward edges between numbered nodes in diagrams
    back = []
    for b in blocks:
        num_of = {}
        for nid, lab in re.findall(r"([A-Za-z][A-Za-z0-9_]*)\s*[\[\(\{]+\s*(\d+)[a-z]?\s", b):
            num_of[nid] = int(lab)
        for line in b.splitlines():
            if "-.->" in line:
                continue  # dashed edges are allowed loops (send back, reopen, rerun)
            segs = [re.sub(r"[\[\(\{].*", "", x).strip() for x in re.split(r"-\.->|-->|==>", re.sub(r"\|[^|]*\|", "", line))]
            for k in range(len(segs) - 1):
                for a_ in segs[k].split("&"):
                    for b_ in segs[k + 1].split("&"):
                        a_, b_ = a_.strip(), b_.strip()
                        if a_ in num_of and b_ in num_of and num_of[a_] > num_of[b_]:
                            back.append(f"{num_of[a_]}->{num_of[b_]}")
    stray += [f"backward edge {x}" for x in back]
    add("stage-numbering-consistent", in_order and not stray,
        f"ledger in flow order={in_order}; diagram numbers not in ledger={stray or 'none'}")

# 4b. Coverage table with all 17 checks
cv = re.search(r"(?m)^#+[^\n]*coverage[^\n]*\n(.*?)(?=\n#+ )", text, re.S | re.I)
if cv:
    rows = [l for l in cv.group(1).splitlines() if re.match(r"\|\s*\d+", l)]
    add("coverage-table", len(rows) >= 17, f"{len(rows)} checks listed")
else:
    add("coverage-table", False, "no coverage table")

# 5. Gaps grouped and phrased as questions
gs = re.search(r"(?m)^#+[^\n]*gap question[^\n]*\n(.*?)(?=\n## |\Z)", text, re.S | re.I)
if gs:
    body = gs.group(1)
    groups = [g for g in ("Blocker", "Clarify", "Nice-to-have") if g.lower() in body.lower()]
    items = [l.strip() for l in body.splitlines() if re.match(r"\s*(?:[-*]|\d+\.)\s", l)]
    nonq = [l[:80] for l in items if "?" not in l]
    add("gaps-grouped-as-questions", len(groups) == 3 and items and not nonq,
        f"groups={groups}; items={len(items)}; non-question items={nonq[:5]}")
else:
    add("gaps-grouped-as-questions", False, "no gap section found")

# 7. Assumptions labelled
a = re.search(r"(?m)^#+[^\n]*assumption[^\n]*\n(.*?)(?=\n## |\Z)", text, re.S | re.I)
add("assumptions-labelled", a and "ASSUMPTION" in text, "section present" if a else "no assumptions section")

if "--skeleton" in sys.argv:
    q = re.search(r"(?mi)^#+\s*answer these first", text)
    first_diag = text.find("```mermaid")
    add("questions-first", q and (first_diag == -1 or q.start() < first_diag),
        "questions heading before first diagram" if q else "no 'Answer these first' heading")

out = {"expectations": results}
if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=2)
for r in results:
    print(("PASS " if r["passed"] else "FAIL ") + r["text"] + " — " + str(r["evidence"]))
