"""Manual curation of auto-found jobs. Usage: curate.py filtered.json out.json
score>=3: keep unless in DROP_HIGH; score<=2: keep only if in KEEP_LOW."""
import sys, json, re
src, out = sys.argv[1:3]
jobs = json.load(open(src, encoding="utf-8"))

DROP_HIGH = [("armstrong",""),("european x-?ray|european xfel",""),("emancipation",""),("eramet",""),("^ibm$","algorithm"),
  ("intelli search",""),("prescience",""),("schr.dinger",""),("urban company",""),("^ve3$",""),("avient",""),("beyond gravity",""),
  ("european space agency",""),("^focused$",""),("glacier",""),("inria",""),("mbryonics",""),("q\\.ant",""),("tu delft",""),
  ("vtt","computational"),("zeiss","systems engineer"),("zurich instruments","software"),("x-fab sarawak",""),("classiq",""),
  ("constructor","simulation"),("^dover india$",""),("ims nanofabrication gmbh",""),("^nanoscribe$",""),("qpiai","quantum ai"),
  ("tata electronics","walk in"),("thrustme",""),("applied materials$","electronics test"),("formfactor",""),("thermo fisher","cryo-tem"),
  ("^silex$",""),("quantumdiamonds","global service")]
KEEP_LOW = [("^asml$","field applications"),("applied materials india",""),("atom computing",""),
  ("^black semiconductor$","plating|cmp|wet cleaning"),("bosch sensortec","mems"),("^brunel$","litography|lithography"),("coherent","metrology|failure"),
  ("diamond foundry",""),("ge vernova","materials"),("gxp technologies india pvt","panel lithography"),("groove quantum",""),("heraeus","metrology"),
  ("iqm",""),("infineon","unit process"),("institut photovolta",""),("^intel$","defect metrology"),("larsen","quantum computing"),
  ("micron","opc"),("morphotonics",""),("neurophos",""),("nopo","swcnt"),("nordamps",""),("nova ltd",""),("orbit & skyline",""),
  ("oxford instruments",""),("phoqtek",""),("proxima fusion",""),("qpiai","wet etch"),("quandela",""),("quantware",""),("quantum logic",""),
  ("quantum machines",""),("smart photonics",""),("stmicroelectronics",""),("scouto",""),("sitime",""),("silex microsystems",""),
  ("swabian",""),("tata electronics","cvd"),("tyndall",""),("^ust$","wet bench"),("urenco",""),("vishay siliconix","dryetch"),
  ("zeiss","maskrepair"),("ams osram",""),("elichens",""),("encontec",""),("eyeo",""),("3 p services",""),("analog devices","process development"),
  ("dream aerospace","")]
DOMFIX = [("orbit & skyline|quest global","EQ"),("silex|coherent|smart photonics|sitime|neurophos|nordamps|diamond foundry|encontec|eyeo|polar light|ardora|ciena|ncodin|infab|vishay|^ust$|intel","FAB"),
  ("tyndall|institut photovolta|silicon austria","RTO"),("urenco|proxima fusion|dream aerospace|nopo|ge vernova|heraeus|qcells|rivercell|exxonmobil","CRD"),
  ("swabian|oxford instruments|nanoscribe","INS"),("scouto|quantum logic|starforge|eleqtron|invisions|quantum futures|quantumdiamonds|phoqtek|constructor","QT"),
  ("elichens|3 p services|breega","OTH")]

def hit(rules, j):
    co, ti = j["co"].lower(), j["role"].lower()
    return any(re.search(c, co) and (not t or re.search(t, ti)) for c, t in rules)

keep = []
for j in jobs:
    ok = (j["_score"] >= 3 and not hit(DROP_HIGH, j)) or (j["_score"] <= 2 and hit(KEEP_LOW, j))
    if not ok: continue
    for c, d in DOMFIX:
        if re.search(c, j["co"].lower()): j["dom"] = d; break
    j.pop("_hits", None)
    keep.append(j)
json.dump(keep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
print("kept", len(keep), "of", len(jobs))
print(Counter(j["cty"] for j in keep).most_common()); print(Counter(j["dom"] for j in keep)); print(Counter(j["fit"] for j in keep)); print(Counter(j["board"] for j in keep))
print("dates:", min(j["p"] for j in keep if j["p"]), "->", max(j["p"] for j in keep if j["p"]), "| no date:", sum(1 for j in keep if not j["p"]))
