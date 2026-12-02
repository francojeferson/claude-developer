"""Official CCDV-F blueprint (exam guide, v1.0 weights; valid through 6 Dec 2026)."""

DOMAINS = {
    1: ("Agents and Workflows", 14.7),
    2: ("Applications and Integration", 33.1),
    3: ("Claude Code", 3.1),
    4: ("Eval, Testing, and Debugging", 2.6),
    5: ("Model Selection and Optimization", 16.8),
    6: ("Prompt and Context Engineering", 11.0),
    7: ("Security and Safety", 8.1),
    8: ("Tools and MCPs", 10.6),
}

SKILLS = {
    "1.1": ("Agent Architecture", 4.5),
    "1.2": ("Agent Construction with Claude", 5.3),
    "1.3": ("Agent Patterns and Frameworks", 4.9),
    "2.1": ("Understanding Requirements", 3.4),
    "2.2": ("Systems Life Cycle", 2.8),
    "2.3": ("Claude API Mechanics", 6.8),
    "2.4": ("Software Engineering Foundations", 7.4),
    "2.5": ("Claude Application Design", 8.6),
    "2.6": ("Configuration Management", 4.1),
    "3.1": ("Claude Code Operation", 3.1),
    "4.1": ("Debugging and Error Handling", 2.6),
    "5.1": ("LLM Fundamentals", 5.2),
    "5.2": ("Technical Fundamentals", 6.1),
    "5.3": ("Model Selection and Tradeoffs", 2.7),
    "5.4": ("Cost and Token Management", 2.8),
    "6.1": ("Context Engineering", 3.8),
    "6.2": ("Prompt Engineering", 4.6),
    "6.3": ("Output Handling", 2.6),
    "7.1": ("AI Application Security", 3.2),
    "7.2": ("Guardrails and Safe Deployment", 2.3),
    "7.3": ("Claude Hooks", 1.0),
    "7.4": ("Identity, Secrets, and Key Management", 1.6),
    "8.1": ("Tool Implementation", 4.4),
    "8.2": ("MCP Server Development", 2.1),
    "8.3": ("Agentic Customization", 4.1),
}


def domain_of(skill: str) -> int:
    return int(skill.split(".")[0])


def _selfcheck() -> None:
    assert abs(sum(w for _, w in DOMAINS.values()) - 100.0) < 1e-6
    assert abs(sum(w for _, w in SKILLS.values()) - 100.0) < 1e-6
    for d, (_, w) in DOMAINS.items():
        s = sum(sw for k, (_, sw) in SKILLS.items() if domain_of(k) == d)
        assert abs(s - w) < 1e-6, (d, s, w)


_selfcheck()
