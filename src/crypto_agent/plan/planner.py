from __future__ import annotations

from crypto_agent.models import Challenge, ClassificationResult, PlanRecord, TemplateRecord


def build_plan(
    challenge: Challenge,
    classification: ClassificationResult,
    templates: list[TemplateRecord],
) -> PlanRecord:
    primary = classification.top_k[0]["category"]
    template_names = [template.name for template in templates]
    top_template = templates[0].name if templates else "no_template"
    return PlanRecord(
        primary_category=primary,
        candidate_categories=[entry["category"] for entry in classification.top_k],
        template_names=template_names,
        hypotheses=[
            f"The challenge is most likely a {primary} problem.",
            f"The first template to validate is {top_template}.",
        ],
        assumptions=[
            f"Metadata category is {challenge.category}.",
            (
                f"Checked-in solver {challenge.solver_path} is the current execution target."
                if challenge.solver_path
                else "No checked-in solver is present, so template-driven generation may be required."
            ),
        ],
        checks=[
            "Classification evidence is consistent with the attachment contents.",
            "Top-ranked template prerequisites appear in the challenge statement or files.",
            "Solver exits with return code 0.",
            "Stdout contains a flag-like token or the expected flag.",
        ],
        fallback_paths=[
            "Try the second-ranked category if the top template assumptions fail.",
            "Escalate to a repair loop or richer script generation if the first scaffold fails.",
        ],
        generated_artifacts=[
            "normalized signals",
            "category ranking",
            "template shortlist",
            "execution log",
        ],
        executor_target=challenge.solver_path,
        success_condition=f"Extract expected flag {challenge.expected_flag}.",
    )
