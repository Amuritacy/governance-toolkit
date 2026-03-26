"""
Governance Assessment Toolkit
Institutional assessment framework for governance, electoral integrity,
and public administration reform — based on OSCE/ODIHR and EU methodologies.

Author: Amra Gadzo | github.com/Amuritacy
"""

import csv
import os
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional


# ─── Assessment Dimensions ───────────────────────────────────────────────────

GOVERNANCE_DIMENSIONS = {
    "Rule of Law & Constitutionalism": {
        "Constitutional Framework": [
            "Constitution guarantees fundamental rights",
            "Independent constitutional review mechanism",
            "Constitutional amendments require supermajority",
            "Judicial independence enshrined in law",
        ],
        "Judicial Independence": [
            "Transparent judicial appointment process",
            "Security of judicial tenure",
            "Judicial decisions publicly available",
            "Court backlogs within acceptable limits",
            "Legal aid system operational",
        ],
        "Anti-Corruption": [
            "Asset declaration system for public officials",
            "Conflict of interest rules and enforcement",
            "Independent anti-corruption body operational",
            "Whistleblower protection legislation",
            "Public procurement transparency",
        ],
    },
    "Democratic Institutions & Electoral Integrity": {
        "Electoral Legal Framework": [
            "Universal suffrage guaranteed",
            "Electoral law accessible and stable",
            "Dispute resolution mechanism timely and effective",
            "Candidate registration requirements proportionate",
        ],
        "Electoral Administration": [
            "Election management body independent and impartial",
            "Voter register accurate and publicly verifiable",
            "Election day procedures transparent",
            "Counting and tabulation verifiable",
            "Results publication timely and granular",
        ],
        "Political Pluralism": [
            "Freedom to form and join political parties",
            "Party registration requirements proportionate",
            "Campaign finance regulation and transparency",
            "Equal access to public media for candidates",
        ],
        "Civil Society & Media": [
            "Freedom of association guaranteed and practised",
            "Independent media outlets operational",
            "No undue restrictions on online expression",
            "Domestic election observation permitted",
        ],
    },
    "Public Administration & Service Delivery": {
        "Administrative Capacity": [
            "Civil service merit-based recruitment",
            "Training and capacity development programme",
            "Performance management system",
            "Digital government services available",
        ],
        "Transparency & Accountability": [
            "Freedom of information legislation enacted",
            "Proactive disclosure of government data",
            "Ombudsman or complaints mechanism",
            "Parliamentary oversight effective",
        ],
        "Financial Management": [
            "Budget process transparent and participatory",
            "Supreme audit institution independent",
            "Audit findings followed up and published",
            "Internal audit function operational",
        ],
    },
    "Human Rights & Fundamental Freedoms": {
        "Civil & Political Rights": [
            "Freedom of expression protected",
            "Freedom of peaceful assembly protected",
            "Freedom of religion or belief protected",
            "Right to privacy respected",
            "Prohibition of torture and ill-treatment",
        ],
        "Minority & Vulnerable Group Rights": [
            "Anti-discrimination legislation comprehensive",
            "Minority language rights protected",
            "Disability inclusion in public services",
            "Gender equality measures implemented",
        ],
        "Human Rights Institutions": [
            "National human rights institution accredited (Paris Principles)",
            "Ratification of core international HR instruments",
            "Treaty body recommendations followed up",
        ],
    },
}

RATING_SCALE = {
    0: "Not established",
    1: "Formally established — not functioning",
    2: "Partially functioning",
    3: "Functioning with significant gaps",
    4: "Substantially compliant",
    5: "Fully compliant / best practice",
}

COMPLIANCE_THRESHOLDS = {
    "Critical": (0, 1),
    "Significant concern": (2, 2),
    "Moderate concern": (3, 3),
    "Largely compliant": (4, 4),
    "Compliant": (5, 5),
}


# ─── Sample assessment (fictitious country) ──────────────────────────────────

SAMPLE_COUNTRY = {
    "name": "Country X",
    "region": "Central and Eastern Europe",
    "assessment_type": "Comprehensive Governance Assessment",
    "assessment_date": str(date.today()),
    "assessed_by": "Amra Gadzo",
    "methodology": "OSCE/ODIHR & EU Governance Assessment Framework",
}

# (rating: 0-5, findings: str, recommendations: str)
SAMPLE_FINDINGS = {
    "Constitution guarantees fundamental rights":           (4, "Bill of Rights enacted 2003; gaps in enforcement", "Strengthen enforcement mechanisms"),
    "Independent constitutional review mechanism":          (3, "Constitutional Court exists but appointments politicised", "Reform appointment process"),
    "Constitutional amendments require supermajority":      (5, "Two-thirds majority required — respected in practice", ""),
    "Judicial independence enshrined in law":               (3, "Formally guaranteed; executive pressure reported", "Implement judicial self-governance"),
    "Transparent judicial appointment process":             (2, "Opaque merit criteria; bar association excluded", "Publish selection criteria and process"),
    "Security of judicial tenure":                          (4, "Lifetime tenure standard; exceptions too broad", "Narrow grounds for dismissal"),
    "Judicial decisions publicly available":                (3, "Higher courts published; first instance not online", "Extend publication to all courts"),
    "Court backlogs within acceptable limits":              (2, "Average case duration 3.2 years (civil)", "Resource allocation and case management reform"),
    "Legal aid system operational":                         (2, "System exists; underfunded and geographically uneven", "Increase funding; expand rural access"),
    "Asset declaration system for public officials":        (4, "E-declarations mandatory; verification limited", "Strengthen verification resources"),
    "Conflict of interest rules and enforcement":           (3, "Rules in place; low enforcement rate (12% in 2023)", "Increase sanctions; improve enforcement"),
    "Independent anti-corruption body operational":         (2, "Agency established; leadership disputed; cases dropped", "Restore independence; review leadership"),
    "Whistleblower protection legislation":                 (3, "Law enacted 2021; limited awareness and uptake", "Awareness campaign; strengthen protection scope"),
    "Public procurement transparency":                      (3, "E-procurement adopted; direct awards still 28%", "Reduce direct award threshold; strengthen oversight"),
    "Universal suffrage guaranteed":                        (5, "No restrictions on voting rights in law", ""),
    "Electoral law accessible and stable":                  (3, "Frequent amendments close to elections noted", "Introduce legislative stability period (12 months)"),
    "Dispute resolution mechanism timely and effective":    (3, "Timelines met; evidence standards inconsistent", "Standardise evidence rules; training for judges"),
    "Candidate registration requirements proportionate":    (4, "Signature thresholds reasonable; deposits high", "Review deposit requirements"),
    "Election management body independent and impartial":   (3, "Statutory independence; budget subject to government approval", "Ensure financial independence"),
    "Voter register accurate and publicly verifiable":      (4, "Regular updates; civil society audit access granted", "Automate out-of-date record removal"),
    "Election day procedures transparent":                  (4, "Domestic and international observers accredited", "Simplify accreditation process"),
    "Counting and tabulation verifiable":                   (3, "Manual count; no end-to-end verifiability", "Introduce results management system"),
    "Results publication timely and granular":              (4, "Polling station level published within 24 hours", ""),
    "Freedom to form and join political parties":           (4, "Legally guaranteed; some administrative barriers", ""),
    "Party registration requirements proportionate":        (3, "National presence requirement burdensome for new parties", "Reduce threshold for new parties"),
    "Campaign finance regulation and transparency":         (2, "Expenditure caps exist; disclosure incomplete; enforcement weak", "Strengthen enforcement and real-time disclosure"),
    "Equal access to public media for candidates":          (2, "Legal requirement; monitoring shows incumbent advantage", "Strengthen public broadcaster independence"),
    "Freedom of association guaranteed and practised":      (4, "Strong in law; NGO registration sometimes delayed", ""),
    "Independent media outlets operational":                (2, "Concentration of ownership; self-censorship reported", "Media ownership transparency law needed"),
    "No undue restrictions on online expression":           (3, "Some content restrictions; court orders required", ""),
    "Domestic election observation permitted":              (5, "Unrestricted domestic observation; active civil society", ""),
    "Civil service merit-based recruitment":                (3, "System in place; political appointments at senior level", "Professionalise senior civil service"),
    "Training and capacity development programme":          (2, "Ad hoc training; no structured programme", "Establish civil service academy"),
    "Performance management system":                        (2, "System exists; not linked to career progression", "Link appraisals to promotion decisions"),
    "Digital government services available":                (3, "42 services online; interoperability gaps", "Implement once-only principle"),
    "Freedom of information legislation enacted":           (4, "Law in place; response rates improving (67% in 2023)", ""),
    "Proactive disclosure of government data":              (3, "Open data portal operational; key datasets missing", "Expand open data mandate"),
    "Ombudsman or complaints mechanism":                    (4, "Ombudsman active; recommendations partly implemented (55%)", "Strengthen follow-up mechanism"),
    "Parliamentary oversight effective":                    (3, "Committees active; opposition access to information limited", ""),
    "Budget process transparent and participatory":         (3, "Documents published; public consultation limited", "Introduce participatory budgeting pilot"),
    "Supreme audit institution independent":                (4, "SAI independent; findings published promptly", ""),
    "Audit findings followed up and published":             (3, "Follow-up rate 61%; no consequence for non-compliance", "Mandate formal response from auditees"),
    "Internal audit function operational":                  (2, "Established in ministries; capacity very limited", "Increase staffing and mandate"),
    "Freedom of expression protected":                      (3, "Defamation still criminal; self-censorship reported", "Decriminalise defamation"),
    "Freedom of peaceful assembly protected":               (3, "Prior notification required; dispersals documented", "Review notification requirements"),
    "Freedom of religion or belief protected":              (4, "Pluralist environment; registration delays for minorities", ""),
    "Right to privacy respected":                           (3, "Data protection law adopted; DPA underresourced", "Strengthen DPA independence and budget"),
    "Prohibition of torture and ill-treatment":             (3, "Legal prohibition; isolated incidents in detention", "Strengthen NPM visits; OPCAT reporting"),
    "Anti-discrimination legislation comprehensive":        (3, "Law adopted; LGBTI+ protections absent", "Extend protected grounds"),
    "Minority language rights protected":                   (4, "Official minority language status in two regions", ""),
    "Disability inclusion in public services":              (2, "CRPD ratified; implementation very limited", "National action plan needed"),
    "Gender equality measures implemented":                 (3, "Gender quota in parliament (30%); pay gap persists", "Strengthen pay transparency measures"),
    "National human rights institution accredited (Paris Principles)": (3, "Established; B-status accreditation", "Strengthen independence for A-status"),
    "Ratification of core international HR instruments":    (4, "Most core treaties ratified; ICRMW outstanding", "Ratify remaining instruments"),
    "Treaty body recommendations followed up":              (2, "Response rate 45%; no systematic tracking", "Establish national tracking mechanism"),
}


# ─── Analysis ─────────────────────────────────────────────────────────────────

@dataclass
class FindingItem:
    dimension: str
    subdimension: str
    indicator: str
    rating: int
    rating_label: str
    compliance_level: str
    findings: str
    recommendations: str

    @property
    def score_pct(self) -> float:
        return round((self.rating / 5) * 100, 1)


@dataclass
class DimensionResult:
    dimension: str
    findings: List[FindingItem] = field(default_factory=list)
    scores_by_subdimension: Dict[str, float] = field(default_factory=dict)

    @property
    def avg_score(self) -> float:
        if not self.findings:
            return 0.0
        return round(sum(f.rating for f in self.findings) / (len(self.findings) * 5) * 100, 1)

    @property
    def critical_findings(self) -> List[FindingItem]:
        return [f for f in self.findings if f.rating <= 1]

    @property
    def concern_findings(self) -> List[FindingItem]:
        return [f for f in self.findings if f.rating == 2]


def _compliance_level(rating: int) -> str:
    for label, (lo, hi) in COMPLIANCE_THRESHOLDS.items():
        if lo <= rating <= hi:
            return label
    return "Unknown"


def run_governance_assessment(findings: dict) -> Dict[str, DimensionResult]:
    results = {}

    for dimension, subdimensions in GOVERNANCE_DIMENSIONS.items():
        dim_result = DimensionResult(dimension=dimension)
        sub_scores: Dict[str, List[int]] = {}

        for subdimension, indicators in subdimensions.items():
            sub_scores[subdimension] = []
            for indicator in indicators:
                if indicator in findings:
                    rating, finding_text, recommendation = findings[indicator]
                else:
                    rating, finding_text, recommendation = 0, "Not assessed", "Conduct assessment"

                item = FindingItem(
                    dimension=dimension,
                    subdimension=subdimension,
                    indicator=indicator,
                    rating=rating,
                    rating_label=RATING_SCALE[rating],
                    compliance_level=_compliance_level(rating),
                    findings=finding_text,
                    recommendations=recommendation,
                )
                dim_result.findings.append(item)
                sub_scores[subdimension].append(rating)

        dim_result.scores_by_subdimension = {
            sub: round(sum(scores) / (len(scores) * 5) * 100, 1)
            for sub, scores in sub_scores.items()
        }
        results[dimension] = dim_result

    return results


def generate_governance_csv(results: Dict[str, DimensionResult], output_dir: str = "outputs") -> str:
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"governance_assessment_{date.today()}.csv")

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "Dimension", "Sub-dimension", "Indicator",
            "Rating (0-5)", "Rating Label", "Score (%)",
            "Compliance Level", "Findings", "Recommendations",
        ])
        writer.writeheader()
        for dim, result in results.items():
            for f_item in result.findings:
                writer.writerow({
                    "Dimension":        f_item.dimension,
                    "Sub-dimension":    f_item.subdimension,
                    "Indicator":        f_item.indicator,
                    "Rating (0-5)":     f_item.rating,
                    "Rating Label":     f_item.rating_label,
                    "Score (%)":        f_item.score_pct,
                    "Compliance Level": f_item.compliance_level,
                    "Findings":         f_item.findings,
                    "Recommendations":  f_item.recommendations,
                })
    return filepath


def generate_governance_report(
    results: Dict[str, DimensionResult],
    country: dict,
    output_dir: str = "outputs",
) -> str:
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"governance_report_{date.today()}.txt")

    all_findings = [f for r in results.values() for f in r.findings]
    total = len(all_findings)
    avg_overall = round(sum(f.rating for f in all_findings) / (total * 5) * 100, 1)
    critical = [f for f in all_findings if f.rating <= 1]
    recommendations = [f for f in all_findings if f.recommendations]

    with open(filepath, "w", encoding="utf-8") as out:
        w = lambda s="": out.write(s + "\n")

        w("=" * 72)
        w(f"  GOVERNANCE ASSESSMENT REPORT")
        w(f"  {country['name']}  |  {country['region']}")
        w(f"  {country['assessment_type']}")
        w(f"  Date: {country['assessment_date']}  |  Assessor: {country['assessed_by']}")
        w(f"  Methodology: {country['methodology']}")
        w("=" * 72)
        w()
        w(f"  OVERALL GOVERNANCE SCORE: {avg_overall:.1f}%")
        w(f"  Indicators assessed:      {total}")
        w(f"  Critical concerns:        {len(critical)}")
        w(f"  Recommendations:          {len([f for f in recommendations if f.recommendations])}")
        w()

        # Dimension overview
        w("DIMENSION SCORES")
        w("-" * 72)
        for dim, result in results.items():
            bar = "█" * int(result.avg_score / 5) + "░" * (20 - int(result.avg_score / 5))
            short = dim[:38]
            w(f"  {short:<40} {bar} {result.avg_score:>5.1f}%")
        w()

        # Detailed findings
        for dim, result in results.items():
            w()
            w("=" * 72)
            w(f"  {dim.upper()}")
            w("=" * 72)

            for sub, score in result.scores_by_subdimension.items():
                w()
                w(f"  {sub}  [{score:.1f}%]")
                w("  " + "─" * 50)
                sub_findings = [f for f in result.findings if f.subdimension == sub]
                for f_item in sub_findings:
                    stars = "★" * f_item.rating + "☆" * (5 - f_item.rating)
                    w(f"  {stars}  {f_item.indicator}")
                    w(f"           Status: {f_item.rating_label} — {f_item.compliance_level}")
                    if f_item.findings:
                        w(f"           Findings: {f_item.findings}")
                    if f_item.recommendations:
                        w(f"           Rec: {f_item.recommendations}")
                    w()

        # Priority recommendations
        w("=" * 72)
        w("  PRIORITY RECOMMENDATIONS")
        w("=" * 72)
        w()
        priority_recs = [f for f in all_findings if f.recommendations and f.rating <= 2]
        for i, f_item in enumerate(priority_recs[:15], 1):
            w(f"  {i:>2}. [{f_item.dimension}]")
            w(f"      Indicator: {f_item.indicator}")
            w(f"      Action:    {f_item.recommendations}")
            w()

        w("─" * 72)
        w("Governance Assessment Toolkit | github.com/Amuritacy")
        w("─" * 72)

    return filepath


def print_governance_summary(results: Dict[str, DimensionResult], country_name: str) -> None:
    all_findings = [f for r in results.values() for f in r.findings]
    total = len(all_findings)
    avg = round(sum(f.rating for f in all_findings) / (total * 5) * 100, 1)
    critical = [f for f in all_findings if f.rating <= 1]

    print("\n" + "=" * 60)
    print(f"  GOVERNANCE ASSESSMENT — {country_name.upper()}")
    print("=" * 60)
    print(f"  Overall score:    {avg:.1f}%")
    print(f"  Critical issues:  {len(critical)}")
    print()
    print("  Dimension Scores:")
    for dim, result in results.items():
        short = dim[:35]
        bar = "█" * int(result.avg_score / 5) + "░" * (20 - int(result.avg_score / 5))
        print(f"    {short:<37} {bar} {result.avg_score:.1f}%")
    print()
    if critical:
        print("  Critical Concerns:")
        for f in critical[:5]:
            print(f"    ✗ {f.indicator}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    results = run_governance_assessment(SAMPLE_FINDINGS)
    print_governance_summary(results, SAMPLE_COUNTRY["name"])

    os.makedirs("outputs", exist_ok=True)
    csv_path = generate_governance_csv(results)
    report_path = generate_governance_report(results, SAMPLE_COUNTRY)
    print(f"  CSV:    {csv_path}")
    print(f"  Report: {report_path}\n")
