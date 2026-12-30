"""Scrape LinkedIn / Indeed / Naukri via JobSpy for physics-PhD industry roles (India + EU)."""
import os, sys, time, random, threading
import pandas as pd
from jobspy import scrape_jobs

OUT = sys.argv[1]
CA = os.environ.get("JOBSPY_CA_BUNDLE") or None  # optional: CA bundle for corporate TLS proxies
HOURS = 1440  # ~60 days -> posted since ~1 Nov 2026

TERMS = ["x-ray diffraction", "XRD", "materials characterization", "thin film", "cryogenic",
         "quantum hardware", "superconducting quantum", "semiconductor process engineer",
         "metrology engineer", "lithography engineer", "nanofabrication", "cleanroom engineer",
         "physicist", "graphene", "2D materials", "application scientist", "device characterization",
         "failure analysis engineer", "magnetic measurement", "materials scientist", "R&D scientist physics"]
SUB = ["x-ray diffraction", "materials characterization", "thin film", "cryogenic", "quantum hardware",
       "semiconductor process engineer", "metrology engineer", "lithography engineer", "physicist",
       "application scientist", "materials scientist", "failure analysis engineer"]
EU_MAIN = ["Germany", "Netherlands", "France", "Belgium", "Austria", "Finland"]
EU_MORE = ["Ireland", "Italy", "Spain", "Sweden", "Denmark", "Czech Republic", "Portugal", "Poland"]

frames, lock = [], threading.Lock()

def run(site, term, region, **kw):
    for attempt in range(2):
        try:
            df = scrape_jobs(site_name=[site], search_term=term, hours_old=HOURS, verbose=0, ca_cert=CA, **kw)
            if len(df):
                df["q_site"], df["q_term"], df["q_region"] = site, term, region
                with lock: frames.append(df)
            print(f"{site:8} {region:14} {term:32} -> {len(df)}", flush=True)
            return len(df)
        except Exception as e:
            print(f"{site:8} {region:14} {term:32} ERR {type(e).__name__}: {str(e)[:120]}", flush=True)
            time.sleep(10)
    return 0

def indeed():
    for t in TERMS: run("indeed", t, "India", country_indeed="india", location="India", results_wanted=40)
    for c in EU_MAIN:
        for t in TERMS: run("indeed", t, c, country_indeed=c.lower(), location=c, results_wanted=40)
    for c in EU_MORE:
        for t in SUB: run("indeed", t, c, country_indeed=c.lower(), location=c, results_wanted=30)

def linkedin():
    zero_streak = 0
    for region in ["India", "European Union"]:
        for t in TERMS:
            n = run("linkedin", t, region, location=region, results_wanted=30)
            zero_streak = zero_streak + 1 if n == 0 else 0
            if zero_streak >= 5:
                print("linkedin: 5 empty results in a row (likely rate-limited) - stopping", flush=True); return
            time.sleep(random.uniform(4, 8))

def naukri():
    for t in TERMS:
        run("naukri", t, "India", location="India", results_wanted=40)
        time.sleep(random.uniform(1, 3))

threads = [threading.Thread(target=f) for f in (indeed, linkedin, naukri)]
[t.start() for t in threads]; [t.join() for t in threads]
df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
df.to_csv(OUT, index=False)
print("TOTAL rows", len(df), "unique urls", df["job_url"].nunique() if len(df) else 0)
