"""Explainable deterministic candidate/job matching, not an ATS score."""
from career_intelligence.schemas import CandidateProfile, CompatibilityReport, JobAnalysis, MatchItem


def analyze_compatibility(candidate: CandidateProfile, job: JobAnalysis) -> CompatibilityReport:
    corpus = " ".join([*candidate.skills, *candidate.experience, *candidate.education, *candidate.projects]).lower()
    weighted = {"required": 3, "preferred": 1, "unspecified": 2}
    matches = []
    for requirement in job.requirements:
        terms = [w for w in requirement.text.lower().split() if len(w) > 3]
        evidence = [line for line in [*candidate.skills, *candidate.experience, *candidate.education, *candidate.projects]
                    if any(term in line.lower() for term in terms)]
        matches.append(MatchItem(requirement=requirement.text, priority=requirement.priority,
                                 matched=bool(evidence), evidence=evidence[:3]))
    if not matches:
        return CompatibilityReport(score=0, methodology="No extractable job requirements; no score calculated.",
                                   limitations=["This heuristic is not an official ATS score and does not assess semantic equivalence."],
                                   matches=[], gaps=[], missing_information=["Job requirements could not be identified."])
    total = sum(weighted[m.priority] for m in matches)
    score = round(100 * sum(weighted[m.priority] for m in matches if m.matched) / total, 1)
    gaps = [m.requirement for m in matches if not m.matched]
    return CompatibilityReport(score=score,
        methodology="Weighted exact-term evidence coverage: required=3, unspecified=2, preferred=1; matched when a meaningful requirement term appears in candidate evidence.",
        limitations=["Not an official ATS score.", "Keyword matching can miss equivalent wording or overstate weak matches.", "Does not judge quality, seniority, context, or truth beyond supplied resume text."],
        matches=matches, gaps=gaps, missing_information=[] if candidate.evidence else ["Candidate evidence is limited or unavailable."])
