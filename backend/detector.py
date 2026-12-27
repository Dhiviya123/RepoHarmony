import re


def split_instructions(text):
    """Split Markdown instructions into individual statements."""

    statements = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Ignore Markdown headings
        if line.startswith("#"):
            continue

        # Remove Markdown bullet markers
        line = re.sub(r"^[-*]\s+", "", line)

        if line:
            statements.append(line)

    return statements


def identify_category(statement):
    """Identify the category and meaning of an instruction."""

    text = statement.lower()

    # Category 1: Test commands
    if re.search(r"\bpytest\b", text):
        return "test_command", "pytest"

    if re.search(r"\bunittest\b", text):
        return "test_command", "unittest"

    # Category 2: Backend frameworks
    if re.search(r"\bflask\b", text):
        return "framework_conflict", "flask"

    if re.search(r"\bdjango\b", text):
        return "framework_conflict", "django"

    # Category 3: Database file restrictions
    if "database" in text:

        if re.search(
            r"\b(do not|don't|never|cannot|must not)\b.*\bmodif",
            text
        ):
            return "file_restriction", "deny"

        if re.search(
            r"\b(can|may|allowed to)\b.*\bmodif",
            text
        ):
            return "file_restriction", "allow"

        if re.search(
            r"\bmodif.*\b(can|may|allowed)\b",
            text
        ):
            return "file_restriction", "allow"

    return None, None


def detect_conflicts(instructions):
    """Find potential conflicts between instruction files."""

    rules = []

    for item in instructions:

        statements = split_instructions(item["content"])

        for statement in statements:

            category, value = identify_category(statement)

            if category:
                rules.append({
                    "file": item["path"],
                    "category": category,
                    "value": value,
                    "instruction": statement
                })

    conflicts = []
    seen = set()

    category_order = [
        "test_command",
        "framework_conflict",
        "file_restriction"
    ]

    for category in category_order:

        category_rules = [
            rule for rule in rules
            if rule["category"] == category
        ]

        for i in range(len(category_rules)):
            for j in range(i + 1, len(category_rules)):

                first = category_rules[i]
                second = category_rules[j]

                # Only compare different instruction files
                if first["file"] == second["file"]:
                    continue

                # Same value is not a mismatch
                if first["value"] == second["value"]:
                    continue

                pair = (
                    category,
                    tuple(sorted([
                        (first["file"], first["instruction"]),
                        (second["file"], second["instruction"])
                    ]))
                )

                if pair in seen:
                    continue

                seen.add(pair)

                conflicts.append({
                    "conflict_id": f"C{len(conflicts) + 1:03}",
                    "category": category,
                    "file_a": first["file"],
                    "file_b": second["file"],
                    "instruction_a": first["instruction"],
                    "instruction_b": second["instruction"],
                    "status": "potential_conflict"
                })

    return conflicts