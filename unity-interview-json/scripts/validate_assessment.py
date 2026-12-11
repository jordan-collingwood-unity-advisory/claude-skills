"""Check an assessment JSON for structural problems before it is pasted into the platform."""

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_TOP_LEVEL = (
    "id",
    "title",
    "description",
    "questions",
    "settings",
    "deliveryMode",
    "agentPrompt",
    "agentFirstMessage",
)
REQUIRED_QUESTION = ("id", "text", "type", "required", "probeConfig", "variableName")
OBSERVED_TYPE = "dynamic_probe"
MARKDOWN_PATTERN = re.compile(r"[*#`]|^\s*[-•]\s", re.MULTILINE)
CAP_PATTERN = re.compile(r"Ask (\d+) follow-ups?")
NUMBERED_PATTERN = re.compile(r"^\d+\. ", re.MULTILINE)
SNAKE_CASE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")

# Each finding is (level, message) where level is "ERROR" or "WARN".
Finding = tuple[str, str]


def find_placeholders(value: object, path: str) -> list[Finding]:
    """Report any unfilled <<placeholder>> left in a string, at any depth."""
    findings: list[Finding] = []
    if isinstance(value, str):
        if "<<" in value:
            findings.append(("ERROR", f"{path}: unfilled placeholder '<<'"))
    elif isinstance(value, dict):
        for key, item in value.items():
            findings.extend(find_placeholders(item, f"{path}.{key}"))
    elif isinstance(value, list):
        for position, item in enumerate(value):
            findings.extend(find_placeholders(item, f"{path}[{position}]"))
    return findings


def check_question(question: object, position: int) -> list[Finding]:
    """Check one question's fields, spoken text and probe prompt."""
    label = f"questions[{position}]"
    if not isinstance(question, dict):
        return [("ERROR", f"{label}: not an object")]
    findings: list[Finding] = []
    for key in REQUIRED_QUESTION:
        if key not in question:
            findings.append(("ERROR", f"{label}: missing '{key}'"))
    if findings:
        return findings
    if question["type"] != OBSERVED_TYPE:
        findings.append(
            ("WARN", f"{label}: type '{question['type']}' has not been seen working, only '{OBSERVED_TYPE}'")
        )
    if not SNAKE_CASE.match(question["variableName"]):
        findings.append(("ERROR", f"{label}: variableName '{question['variableName']}' is not snake_case"))
    if MARKDOWN_PATTERN.search(question["text"]):
        findings.append(("ERROR", f"{label}: text contains markdown or list characters but is read aloud"))
    probe = question["probeConfig"]
    prompt = probe.get("prompt") if isinstance(probe, dict) else None
    if not isinstance(prompt, str) or not prompt.strip():
        findings.append(("ERROR", f"{label}: probeConfig.prompt is missing or empty"))
        return findings
    if "PURPOSE (never read aloud)" not in prompt:
        findings.append(("WARN", f"{label}: probe prompt has no 'PURPOSE (never read aloud)' line"))
    if "STANDING RULES" in prompt:
        findings.append(("WARN", f"{label}: probe prompt repeats standing rules that belong in agentPrompt"))
    cap = CAP_PATTERN.search(prompt)
    if cap:
        listed = len(NUMBERED_PATTERN.findall(prompt.split("SPECIFIC RULES")[0]))
        if int(cap.group(1)) > listed:
            findings.append(
                ("ERROR", f"{label}: cap is {cap.group(1)} but only {listed} follow-ups are listed")
            )
    return findings


def check_questions(questions: object) -> list[Finding]:
    """Check the question list: shape, ids, order and variable names."""
    if not isinstance(questions, list) or not questions:
        return [("ERROR", "questions: must be a non-empty list")]
    findings: list[Finding] = []
    for position, question in enumerate(questions):
        findings.extend(check_question(question, position))
    ids = [q["id"] for q in questions if isinstance(q, dict) and "id" in q]
    names = [q["variableName"] for q in questions if isinstance(q, dict) and "variableName" in q]
    if len(set(ids)) != len(ids):
        findings.append(("ERROR", "questions: duplicate ids"))
    if ids != [f"q{n}" for n in range(1, len(ids) + 1)]:
        findings.append(("WARN", f"questions: ids {ids} are not q1..q{len(ids)} in order"))
    if len(set(names)) != len(names):
        findings.append(("ERROR", "questions: duplicate variableName"))
    return findings


def check_agent_fields(data: dict) -> list[Finding]:
    """Check agentPrompt and agentFirstMessage, and that they agree."""
    findings: list[Finding] = []
    prompt = data["agentPrompt"]
    first = data["agentFirstMessage"]
    if not isinstance(prompt, str) or not prompt.strip():
        return [("ERROR", "agentPrompt: missing or empty")]
    if not isinstance(first, str) or not first.strip():
        return [("ERROR", "agentFirstMessage: missing or empty")]
    for tool in ("record_answer", "end_call"):
        if tool not in prompt:
            findings.append(("ERROR", f"agentPrompt: does not mention {tool}"))
    if first != first.strip():
        findings.append(("WARN", "agentFirstMessage: has leading or trailing whitespace"))
    if MARKDOWN_PATTERN.search(first):
        findings.append(("ERROR", "agentFirstMessage: contains markdown but is read aloud"))
    if first.strip() not in prompt:
        findings.append(("WARN", "agentFirstMessage: the opening line is not quoted in agentPrompt's Greeting section"))
    return findings


def validate(data: object) -> list[Finding]:
    """Run every check and return all findings."""
    if not isinstance(data, dict):
        return [("ERROR", "top level: not an object")]
    findings: list[Finding] = []
    for key in REQUIRED_TOP_LEVEL:
        if key not in data:
            findings.append(("ERROR", f"top level: missing '{key}'"))
    if findings:
        return findings
    findings.extend(check_questions(data["questions"]))
    findings.extend(check_agent_fields(data))
    findings.extend(find_placeholders(data, "$"))
    return findings


def main() -> int:
    """Read the file named on the command line, print findings, return an exit code."""
    parser = argparse.ArgumentParser(description="Validate an assessment JSON.")
    parser.add_argument("path", type=Path, help="Path to the assessment JSON file")
    args = parser.parse_args()
    data = json.loads(args.path.read_text(encoding="utf-8"))
    findings = validate(data)
    for level, message in findings:
        print(f"{level}: {message}")
    errors = sum(1 for level, _ in findings if level == "ERROR")
    warnings = len(findings) - errors
    print(f"{errors} errors, {warnings} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
