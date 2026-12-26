import re


def identify_test_framework(text):
    text = text.lower()

    if re.search(r"\bpytest\b", text):
        return "pytest"

    if re.search(r"\bunittest\b", text):
        return "unittest"

    return None


def detect_conflicts(instructions):
    test_rules = []

    for item in instructions:
        framework = identify_test_framework(
            item["content"]
        )

        if framework:
            test_rules.append({
                "file": item["path"],
                "framework": framework,
                "instruction": item["content"].strip()
            })

    conflicts = []

    for i in range(len(test_rules)):
        for j in range(i + 1, len(test_rules)):

            first = test_rules[i]
            second = test_rules[j]

            if first["framework"] != second["framework"]:
                conflicts.append({
                    "conflict_id": f"C{len(conflicts) + 1:03}",
                    "category": "test_command",
                    "file_a": first["file"],
                    "file_b": second["file"],
                    "instruction_a": first["instruction"],
                    "instruction_b": second["instruction"],
                    "status": "potential_conflict"
                })

    return conflicts
