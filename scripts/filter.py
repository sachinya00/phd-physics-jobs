"""Filter + classify JobSpy results into dashboard schema. Usage: filter.py raw.csv index.html out.json"""
import sys, re, json, difflib
import pandas as pd

raw, html_path, out = sys.argv[1:4]
df = pd.read_csv(raw, dtype=str).fillna("")
print("raw rows", len(df))

EU = {"Austria","Belgium","Bulgaria","Croatia","Cyprus","Czech Republic","Czechia","Denmark","Estonia","Finland","France","Germany",
      "Greece","Hungary","Ireland","Italy","Latvia","Lithuania","Luxembourg","Malta","Netherlands","Poland","Portugal","Romania",
      "Slovakia","Slovenia","Spain","Sweden"}
CODE = {"IN":"India","DE":"Germany","NL":"Netherlands","FR":"France","BE":"Belgium","AT":"Austria","FI":"Finland","IE":"Ireland",
        "IT":"Italy","ES":"Spain","SE":"Sweden","DK":"Denmark","CZ":"Czech Republic","PT":"Portugal","PL":"Poland","LU":"Luxembourg",
        "Deutschland":"Germany","Nederland":"Netherlands","Österreich":"Austria","Belgique":"Belgium","België":"Belgium","Czechia":"Czech Republic",
        "Italia":"Italy","España":"Spain","Sverige":"Sweden","Danmark":"Denmark","Suomi":"Finland","Polska":"Poland"}
CITY = {"bangalore":"Bengaluru","bengaluru urban":"Bengaluru","bengaluru rural":"Bengaluru","gurgaon":"Gurugram","münchen":"Munich",
        "muenchen":"Munich","new delhi":"New Delhi","delhi":"New Delhi","bombay":"Mumbai","navi mumbai":"Navi Mumbai","köln":"Cologne",
        "den haag":"The Hague","'s-hertogenbosch":"Den Bosch","wien":"Vienna","praha":"Prague","milano":"Milan","bruxelles":"Brussels",
        "brussel":"Brussels","göteborg":"Gothenburg","københavn":"Copenhagen","lisboa":"Lisbon","warszawa":"Warsaw"}

# ---------- exclusions ----------
X_TITLE = re.compile(r"\b(intern(ship)?|praktik|werkstudent|working student|student|thesis|masterarbeit|bachelorarbeit|stagiaire|stage\b|alternan|"
    r"apprenti|ausbildung|trainee|phd (position|student|candidate|project|opportunit)|doktorand|doctorant|th[eè]se|doctoral|"
    r"professor|lecturer|faculty|teacher|tutor|mentor|freelance|radiograph|x-?ray tech|technician|technicien|techniker|nurse|"
    r"director|head of|vice president|\bvp\b|chief|sales|account manager|business development|marketing|recruit|hr |"
    r"driver|welder|electrician|mechanic|operator|assembler|warehouse|teaching|school|counsel|lawyer|patent attorney|"
    r"physiotherap|physician|medical physicist|radiation|dosimetr|clinical|pharma|biolog|chemist\b|medical)\b", re.I)
X_COMPANY = re.compile(r"(universit|universiteit|université|universität|università|universidad|college|school|hospital|clinic|"
    r"institute of technology|indian institute|\biit\b|iiser|\bnit\b|max planck|helmholtz|cnrs|inserm|recruitment cell|"
    r"iitk foundation|consortium|academy|academie|bharati|vidyapeeth)", re.I)
ROLE_WORD = re.compile(r"(engineer|scientist|physicist|researcher|specialist|analyst|developer|expert|technologist|r&d|research|"
    r"ingénieur|ingenieur|wissenschaftler|physiker|onderzoeker|lead|associate|integrat|metrolog)", re.I)

# ---------- relevance ----------
T_STRONG = [r"physicist", r"\bxrd\b", r"x-?ray", r"diffract", r"crystallograph", r"cryo", r"quantum", r"superconduct", r"qubit",
    r"thin[- ]film", r"graphene", r"\b2d\b", r"metrolog", r"litho", r"nanofab", r"clean ?room", r"characteri[sz]ation",
    r"materials? (scientist|engineer|science|development|research)", r"process (engineer|integration|development)", r"device (engineer|physic|development|characteri)",
    r"failure analysis", r"applications? (scientist|specialist|engineer)", r"magnet", r"semiconductor", r"wafer", r"epitax",
    r"deposition", r"\betch", r"spectroscop", r"microscop", r"physics", r"photonic", r"optical (engineer|metrology|physic)",
    r"yield", r"reliability", r"fab\b", r"r&d (engineer|scientist)", r"research scientist", r"surface", r"vacuum"]
D_TERMS = {"xrd":r"\bxrd\b|x-ray diffraction|xrr\b|saxs", "cryogenic/low-T":r"cryogen|low[- ]temperature|dilution refrigerator|cryostat|millikelvin",
    "PPMS/SQUID/magnetometry":r"ppms|squid|magnetometr|magnetic (measurement|material|propert)|spintronic",
    "transport/electrical characterization":r"transport measurement|hall effect|electrical characteri[sz]|probe station|i-v|c-v|device characteri",
    "lithography":r"lithograph|e-beam|electron[- ]beam|photoresist|mask aligner", "cleanroom":r"clean ?room|nanofab|microfab",
    "thin films":r"thin[- ]film|sputter|\bcvd\b|\bald\b|\bmbe\b|\bpld\b|epitax", "2D materials":r"graphene|2d material|two-dimensional|van der waals|\btmd|mos2|\bhbn\b",
    "AFM/SEM/TEM/XPS":r"\bafm\b|\bsem\b|\btem\b|\bxps\b|raman|ellipsometr", "semiconductor":r"semiconductor|wafer|\bfab\b|cmos",
    "quantum":r"quantum|qubit|superconduct", "PhD":r"\bph\.?d|doctorate|doctoral degree|promotion", "physics":r"physic",
    "Python/data analysis":r"python|data analy|matlab|machine learning|statistic|\bjmp\b"}
SK = {"X":r"\bxrd\b|x-ray|diffract|crystallograph|saxs|\bxrr\b", "LT":r"cryo|low[- ]temperature|dilution refrigerator|millikelvin|superconduct",
    "EC":r"electrical characteri|transport measurement|hall effect|probe station|device characteri|electrical test|parametric test|i-v|c-v",
    "MG":r"magnet|squid|ppms|spintronic", "LC":r"lithograph|clean ?room|nanofab|e-beam|photoresist|\betch|wafer",
    "TF":r"thin[- ]film|deposition|sputter|\bcvd\b|\bald\b|\bmbe\b|\bpld\b|epitax|materials characteri|\bafm\b|\bxps\b",
    "DP":r"python|data analy|machine learning|matlab|statistic|\bjmp\b|data scien", "2D":r"graphene|2d material|two-dimensional|van der waals|\btmd\b|mos2|\bhbn\b"}

DOMS = [("FAB",r"micron|tata electronics|intel\b|infineon|globalfoundries|esmc|tsmc|bosch|stmicro|\bnxp|x-fab|nexperia|soitec|texas instruments|analog devices|sandisk|western digital|samsung|onsemi|renesas|kaynes|cg semi|ams.?osram|osram|wolfspeed|vishay|elmos|sicsem|polymatech|semikron|ixys|melexis|prophesee|tower semi|bharat electronics"),
    ("EQ",r"asml|lam research|\bkla\b|applied materials|zeiss|ev group|\bevg\b|asm international|\basm\b|tokyo electron|suss|raith|heidelberg instruments|onto innovation|camtek|hitachi high|nova measuring|besi|nearfield|mapper|trumpf|carl zeiss|nova ltd|morphotonics|singulus|quest global|orbit & skyline"),
    ("QT",r"quantum|\biqm\b|pasqal|quantware|qblox|alice ?& ?bob|quandela|quobly|planqc|qphox|ionq|rigetti|qpiai|qnu|quantinuum|orange qs|delft circuits|qilimanjaro|semiqon|oxford ionics|nordic quantum"),
    ("INS",r"bruker|malvern|anton paar|thermo ?fisher|oxford instruments|rigaku|bluefors|attocube|zurich instruments|quantum design|horiba|park systems|keysight|jeol|panalytical|\bstoe\b|dectris|xenocs|lake ?shore|kiutra|renishaw|tescan|nanoscribe|spectris|agilent|shimadzu|olympus|evident|leica|nikon|hamamatsu|edax|gatan|ametek|nanonics|nt-mdt|wita|specs\b|scienta|focus gmbh|createc|unisoku"),
    ("G2D",r"graphen|black semiconductor|log9|paragraf|applied nanolayers|\b2d\b"),
    ("RTO",r"\bimec\b|\btno\b|\bcea\b|cea-leti|fraunhofer|silicon austria|\bvtt\b|austrian institute of technology|\bait\b|joanneum|\bjrc\b|csem|tyndall|sintef|ikerlan|tecnalia|leti|ihp|ferdinand-braun|\bdlr\b|tyndall|institut photovolta|ipvf"),
    ("CRD",r"shell|\bbp\b|basf|umicore|saint-gobain|reliance|tata steel|\bge\b|ge aerospace|ge vernova|siemens|\babb\b|philips|unilever|exide|ola electric|agratas|northvolt|verkor|powerco|\bacc\b|corning|schott|heraeus|merck|evonik|covestro|solvay|arkema|\bdsm|borealis|totalenergies|eni\b|airbus|safran|thales|honeywell|mahindra|tata motors|bharat forge|amara raja|waaree|adani|hindalco|jsw|vedanta|sabic|dow\b|3m\b|bosch")]
DOMKW = [("QT",r"quantum|qubit"),("G2D",r"graphene|2d material"),("FAB",r"semiconductor|wafer|\bfab\b"),("CRD",r"battery|energy|steel|alloy|catalys")]

def country_city(row):
    loc = [p.strip() for p in row["location"].split(",") if p.strip()]
    cty = ""
    if loc:
        last = loc[-1]
        cty = CODE.get(last, last)
    if cty not in EU and cty != "India":
        r = row["q_region"]
        cty = r if (r in EU or r == "India") else cty
    city = loc[0] if len(loc) >= 2 else ("Not stated" if not loc or loc[0] in (cty, row["q_region"]) else loc[0])
    if city.lower() in ("remote", "hybrid"): city = "Remote/Hybrid"
    city = CITY.get(city.lower(), city)
    return cty, city

def lang_of(desc, title):
    d = " " + desc.lower() + " "
    if re.search(r"fluent (in )?german|german (language|skills|c1|b2|is required|is a must)|deutschkenntnisse|sehr gute deutsch|verhandlungssicher|fließend deutsch|business fluent german", d): return "German"
    if re.search(r"fluent (in )?french|french (is required|is mandatory|language)|français (courant|indispensable|exigé)", d): return "French"
    if re.search(r"fluent (in )?dutch|dutch (is required|language|is a must)|nederlands (vereist|is vereist)|vloeiend nederlands", d): return "Dutch"
    words = re.findall(r"[a-zäöüéèàçß]+", d[:4000])
    if len(words) > 60:
        de = sum(w in ("und","der","die","das","mit","für","wir","sie","ihre","von") for w in words)
        fr = sum(w in ("et","les","des","vous","nous","pour","une","dans","sur","avec") for w in words)
        nl = sum(w in ("en","het","van","een","voor","wij","jij","met","zijn","naar") for w in words)
        en = sum(w in ("and","the","with","you","for","our","will","are","your","we") for w in words)
        best = max([("German",de),("French",fr),("Dutch",nl),("English",en)], key=lambda x: x[1])
        if best[0] != "English" and best[1] > en: return best[0]
    if re.search(r"\b(m/w/d|w/m/d|m/f/d)\b", title.lower()) and not words: return "Unclear"
    return "English"

def years_req(desc):
    ys = [int(m.group(1)) for m in re.finditer(r"(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*\d{0,2}\s*\+?\s*(?:years|yrs|jahre|ans)\b", desc.lower())]
    ys = [y for y in ys if 1 <= y <= 20]
    return min(ys) if ys else None

# ---------- curated (for de-dup) ----------
html = open(html_path, encoding="utf-8").read()
curated = [(c.lower(), r.lower()) for c, r in re.findall(r'\{co:"(.*?)",role:"(.*?)"', html)]
def is_dup(co, title):
    co, title = co.lower(), title.lower()
    for c, r in curated:
        if (c.split()[0] in co or co.split()[0] in c) and difflib.SequenceMatcher(None, re.sub(r"\(.*?\)", "", r), title).ratio() > 0.75:
            return True
    return False

rows, seen_url, seen_key = [], set(), set()
stats = {"excl_title":0,"excl_company":0,"geo":0,"relevance":0,"dup":0,"curated_dup":0}
for _, r in df.iterrows():
    title, co, desc = r["title"].strip(), r["company"].strip(), r.get("description","")
    url = r["job_url"]
    if not title or not co or url in seen_url: stats["dup"] += 1; continue
    seen_url.add(url)
    key = (re.sub(r"\W+"," ",title.lower()).strip(), co.lower())
    if key in seen_key: stats["dup"] += 1; continue
    if X_TITLE.search(title) or not ROLE_WORD.search(title): stats["excl_title"] += 1; continue
    if X_COMPANY.search(co): stats["excl_company"] += 1; continue
    cty, city = country_city(r)
    if cty not in EU and cty != "India": stats["geo"] += 1; continue
    tl, dl = title.lower(), desc.lower()
    tscore = sum(bool(re.search(p, tl)) for p in T_STRONG)
    hits = [k for k, p in D_TERMS.items() if re.search(p, dl)]
    core = [h for h in hits if h not in ("PhD","physics","Python/data analysis","semiconductor","quantum")]
    has_desc = len(dl) > 200
    ok = (tscore >= 1 and (not has_desc or len(core) >= 2 or (len(core) >= 1 and ("PhD" in hits or "physics" in hits)))) or (tscore == 0 and len(core) >= 4 and "physics" in hits)
    if not ok: stats["relevance"] += 1; continue
    if is_dup(co, title): stats["curated_dup"] += 1; continue
    seen_key.add(key)
    text = tl + " " + dl
    sk = [k for k, p in SK.items() if re.search(p, text)] or ["DP"]
    dom = next((d for d, p in DOMS if re.search(p, co.lower())), None) or next((d for d, p in DOMKW if re.search(p, text)), "OTH")
    yrs = years_req(desc)
    senior = re.search(r"\b(senior|sr\.?|staff|principal|lead|manager|expert|architect|head)\b", tl)
    junior = re.search(r"\b(junior|graduate|entry|early[- ]career|associate|fresher|new grad|phd)\b", tl)
    if senior or (yrs is not None and yrs >= 3): fit = "Stretch"
    elif (junior or (yrs is not None and yrs <= 2)) and len(core) >= 2 and ("PhD" in hits or "physics" in hits): fit = "Strong"
    else: fit = "Good"
    lang = lang_of(desc, title) if cty != "India" else "English"
    notes = []
    if yrs is not None: notes.append(f"Mentions {yrs}+ years of experience.")
    if not has_desc: notes.append("No description captured; matched on title only.")
    if lang != "English": notes.append(f"{lang} likely needed.")
    notes.append("Auto-found and auto-classified: check fit and status on the posting.")
    m = ("Mentions: " + ", ".join(hits[:8]) + ".") if hits else "Title matches her profile (" + title + ")."
    board = {"linkedin":"LinkedIn","indeed":"Indeed","naukri":"Naukri","glassdoor":"Glassdoor","google":"Google Jobs"}.get(r["site"], r["site"])
    direct = r.get("job_url_direct","")
    p = r["date_posted"][:10] if re.match(r"\d{4}-\d{2}-\d{2}", r["date_posted"]) else ""
    rows.append(dict(co=co, role=title, city=city, cty=cty, dom=dom, fit=fit, p=p, sk=sk, m=m, n=" ".join(notes),
        url=url, alt=direct if direct and direct != url else "", src="B", board=board, lang=lang,
        _score=tscore*2 + len(core), _hits=len(hits)))

print(stats)
rows.sort(key=lambda x: (-x["_score"], x["co"]))
json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("kept", len(rows))
for x in rows: print(f'{x["_score"]:>2} {x["fit"]:7} {x["cty"][:11]:11} {x["dom"]:3} {x["board"]:8} | {x["co"][:30]:30} | {x["role"][:80]}')
