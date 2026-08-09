import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Bristol123",
    database="Accessibility_Dashboard"
)
cursor = conn.cursor()

# Load WCAG principles
cursor.execute("SELECT wcag_id, wcag_principle FROM Wcag")
wcag_dict = {principle.lower(): wcag_id for wcag_id, principle in cursor.fetchall()}

# Keyword → WCAG principle mapping
WCAG_MAP = {
    "label": "understandable",
    "discernible": "understandable",
    "name": "understandable",
    "link": "understandable",

    "aria": "robust",
    "role": "robust",

    "contrast": "perceivable",
    "alt": "perceivable",
    "image": "perceivable",
    "landmark": "perceivable",
    "heading": "perceivable",

    "touch": "operable",
    "target": "operable",
    "tabindex": "operable",
}

# Principle priority (first match wins)
PRIORITY = ["perceivable", "operable", "understandable", "robust"]

# Load all audits
cursor.execute("SELECT audit_id, audits FROM Audit_result")
audits = cursor.fetchall()

for audit_id, audit_text in audits:
    audit_lower = audit_text.lower()

    matched_principles = set()

    # collect all possible principles for this audit
    for keyword, principle in WCAG_MAP.items():
        if keyword in audit_lower:
            matched_principles.add(principle)

    if not matched_principles:
        continue  # no match → skip

    # pick exactly ONE principle based on priority
    chosen_principle = None
    for p in PRIORITY:
        if p in matched_principles:
            chosen_principle = p
            break

    if chosen_principle is None:
        continue

    wcag_id = wcag_dict[chosen_principle]

    cursor.execute("""
        INSERT IGNORE INTO Wcag_mapping (audit_id, wcag_id)
        VALUES (%s, %s)
    """, (audit_id, wcag_id))

    print(f"Mapped audit_id={audit_id} -> WCAG {chosen_principle}")

conn.commit()
cursor.close()
conn.close()

print("WCAG mapping completed.")