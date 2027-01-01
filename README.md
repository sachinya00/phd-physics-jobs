# Industry Jobs Dashboard: Physics PhD (2D / van der Waals Materials), India & EU

This is a single-page dashboard of **open industry roles** for a Physics PhD with hands-on experience in XRD, low-temperature electrical transport, magnetic measurements (PPMS), lithography/cleanroom work and data analysis. The data was compiled on **30 Dec 2026**.

👉 **Open `index.html` in any browser.** It needs no build step or server and works offline.

## What's inside

| Tab | Contents |
|---|---|
| **Open Roles** | 226 roles: 91 checked by hand on company career sites and 135 auto-found on LinkedIn, Indeed and Naukri (posted Nov–Dec 2026). Filters: search, region, country, city, domain, skill match, fit, posted month, language, source. Card and table views, ★ shortlist (saved in the browser), CSV export. |
| **Upcoming · Jan–Jun 2027** | Recruitment notifications (e.g., SAMEER, DRDO), fab hiring ramps, programmes (ASML PhD Master Class, MSCA, Germany's Opportunity Card) and career fairs (e.g., the DPG spring meeting job fair). |
| **Career Portals** | 65 company careers pages to check regularly. |
| **Visa, Tips & Closed Roles** | EU Blue Card thresholds (2026), watch-outs (language, export control), roles found to be closed, and contacts for speculative applications. |

**📱 Mobile view:** phones (width ≤ 760px) get an Android-style layout automatically. It has a search bar, quick-filter chips, a bottom-sheet for the full filters (the back button closes it), cards that expand on tap, and a bottom bar for switching sections. On a desktop, click **📱 Mobile view** in the header to see a phone preview. To force a layout, add `?view=mobile` or `?view=desktop` to the URL.

**Fit levels:** *Strong* means a fresh PhD can apply and the skills match directly. *Good* means relevant but with some gap. *Stretch* means the role asks for 2–5+ years of industry experience.
Auto-found roles have a **dashed border** and were classified by keyword matching, so read each posting before applying.

## Refreshing the auto-found roles

The scripts in `scripts/` use [JobSpy](https://pypi.org/project/python-jobspy/) (`pip install python-jobspy`).

```bash
cd scripts
# Optional, only if behind a TLS-inspecting proxy:
# export JOBSPY_CA_BUNDLE=/path/to/ca-bundle.pem SSL_CERT_FILE=$JOBSPY_CA_BUNDLE REQUESTS_CA_BUNDLE=$JOBSPY_CA_BUNDLE CURL_CA_BUNDLE=$JOBSPY_CA_BUNDLE
mkdir -p ../data
python scrape.py  ../data/raw.csv                                   # LinkedIn + Indeed + Naukri, last 60 days
python filter.py  ../data/raw.csv ../index.html ../data/filtered.json  # relevance filter + classification
python curate.py  ../data/filtered.json ../data/auto_final.json     # hand-tuned keep/drop rules
python build.py   ../data/auto_final.json ../index.html             # inject into the dashboard
```

On a rerun, a new posting with a weak keyword match is dropped unless it's on the keep list in `curate.py`. Edit those lists to add more.

## Disclaimer

Postings change daily. Always confirm a role is still open on the employer's own site before applying. Scraped data files (`data/`) are not committed.
