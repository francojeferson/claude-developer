"""Official CCDV-F blueprint: Exam Guide v1.1, effective 7 Dec 2026 (70 items, 60 scored, 120 minutes).

Source: Anthropic, "Claude Certified Developer - Foundations Exam Guide", section 5. It lists 24 skills in
8 domains and publishes weights for the domains only. Skill IDs below are this pack's own numbering, in
the order the guide lists the skills.
"""

EXAM_ITEMS = 70
SCORED_ITEMS = 60
EXAM_MINUTES = 120

DOMAINS = {
    1: ("Agents and Workflows", 17.0),
    2: ("Applications and Integration", 20.0),
    3: ("Claude Code", 8.0),
    4: ("Eval, Testing, and Debugging", 10.0),
    5: ("Model Selection and Optimization", 12.0),
    6: ("Prompt and Context Engineering", 15.0),
    7: ("Security and Safety", 8.0),
    8: ("Tools and MCP", 10.0),
}

SKILL_NAMES = {
    "1.1": "Architecture and Runtime Selection",
    "1.2": "Agent SDK Construction and Hooks",
    "1.3": "Agent Pattern Diagnosis",
    "2.1": "Messages API Mechanics",
    "2.2": "Application Boundary and Surface Behavior",
    "2.3": "Configuration and SDLC Integration",
    "2.4": "Integration Resilience",
    "3.1": "Claude Code Operation",
    "3.2": "Claude Code Customization and Extension",
    "4.1": "Evaluation Design",
    "4.2": "Failure-Mode Diagnosis",
    "5.1": "Generation Mechanics and Model Options",
    "5.2": "Model Tier Selection and Release Planning",
    "5.3": "Cost Diagnosis and Optimization",
    "6.1": "Context Management for Long-Running Sessions",
    "6.2": "Prompt Revision",
    "6.3": "Structured Output and Defensive Parsing",
    "6.4": "Grounding and Source Citation",
    "7.1": "Prompt Injection and Jailbreak Defense",
    "7.2": "Deterministic Guardrails and Least Privilege",
    "7.3": "API Key and Credential Handling",
    "8.1": "Tool Design and Response Shaping",
    "8.2": "MCP Server Development and Integration",
    "8.3": "Capability Mechanism Selection",
}


def domain_of(skill: str) -> int:
    return int(skill.split(".")[0])


# shortcut: the guide gives no skill weights, so each skill gets an equal share of its domain; replace if Anthropic publishes them.
SKILLS = {
    s: (name, round(DOMAINS[domain_of(s)][1] / sum(1 for k in SKILL_NAMES if domain_of(k) == domain_of(s)), 3))
    for s, name in SKILL_NAMES.items()
}


def _selfcheck() -> None:
    assert abs(sum(w for _, w in DOMAINS.values()) - 100.0) < 1e-6
    assert len(SKILLS) == 24
    for d, (_, w) in DOMAINS.items():
        s = sum(sw for k, (_, sw) in SKILLS.items() if domain_of(k) == d)
        assert abs(s - w) < 0.01, (d, s, w)


_selfcheck()
