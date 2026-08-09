import csv
import requests
import time
from datetime import datetime

API_KEY = "AIzaSyCvZEmmIdmtoXmwWj-XZZPYtZgOOS5f9ik"
PAGESPEED_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# Run Pagespeed audit for a single URL
def run_audit(url, retries=3):
    params = {
        "url": url,
        "strategy": "desktop",
        "category": ["ACCESSIBILITY", "PERFORMANCE", "BEST_PRACTICES", "SEO"],
        "key": API_KEY
    }

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(PAGESPEED_ENDPOINT, params=params, timeout=60)
            data = response.json()

            if "lighthouseResult" not in data:
                return {"scores": None, "accessibility_audits": None, "error": data.get("error", {}).get("message")}

            categories = data["lighthouseResult"]["categories"]
            audits = data["lighthouseResult"]["audits"]

            # Get accessibility audits
            accessibility_refs = categories["accessibility"]["auditRefs"]
            accessibility_audits = []
            for ref in accessibility_refs:
                audit_id = ref["id"]
                audit = audits.get(audit_id)
                if audit:
                    score = audit.get("score")
                    accessibility_audits.append({
                        "id": audit_id,
                        "title": audit.get("title"),
                        "score": score if score is not None else "NULL"
                    })

            return {
                "scores": {
                    "accessibility": categories["accessibility"]["score"] * 100 if categories["accessibility"]["score"] is not None else "NULL",
                    "performance": categories["performance"]["score"] * 100 if categories["performance"]["score"] is not None else "NULL",
                    "best_practices": categories["best-practices"]["score"] * 100 if categories["best-practices"]["score"] is not None else "NULL",
                    "seo": categories["seo"]["score"] * 100 if categories["seo"]["score"] is not None else "NULL"
                },
                "accessibility_audits": accessibility_audits,
                "error": None
            }

        except requests.exceptions.ReadTimeout:
            print(f"Timeout on {url} (attempt {attempt}/{retries})")
            time.sleep(3)

    return {"scores": None, "accessibility_audits": None, "error": "Failed after retries"}


# Load universities from CSV
def load_urls(filename="universities.csv"):
    urls = []
    with open(filename, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            urls.append((row["University"], row["URL"]))
    return urls


# Save results to CSV with all category scores + only failed accessibility audits
def save_results(results, filename="universities_full_scores.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # Header
        writer.writerow([
            "University",
            "URL",
            "Run Time",
            "Category",
            "Category Score",
            "Audit ID",
            "Audit Title",
            "Audit Score",
            "Result"
        ])

        for r in results:
            run_time = r.get("run_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            scores = r.get("scores", {})

            # Insert all category scores
            for category in ["accessibility", "performance", "best_practices", "seo"]:
                cat_score = scores.get(category, "NULL")

                # Only for accessibility, write failed audits too
                if category == "accessibility" and r.get("accessibility_audits"):
                    for audit in r["accessibility_audits"]:
                        # Only failed audits
                        if audit.get("score") == 0:
                            writer.writerow([
                                r["name"],
                                r["url"],
                                run_time,
                                category,
                                cat_score,
                                audit["id"],
                                audit["title"],
                                audit["score"],
                                "fail"
                            ])
                    # Also write category score even if there is no failed audit
                    if not any(a.get("score") == 0 for a in r["accessibility_audits"]):
                        writer.writerow([r["name"], r["url"], run_time, category, cat_score, "", "", "", ""])
                else:
                    # For other categories, just write the score
                    writer.writerow([r["name"], r["url"], run_time, category, cat_score, "", "", "", ""])


# Batch scan
def batch_scan():
    urls = load_urls()
    results = []

    for name, url in urls:
        print(f"Scanning: {name}")
        run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = run_audit(url)
        result["name"] = name
        result["url"] = url
        result["run_time"] = run_timestamp
        results.append(result)
        time.sleep(3)  # avoid API rate limits

    save_results(results)
    print("Batch scan complete. CSV file with all scores generated.")


if __name__ == "__main__":
    batch_scan()
