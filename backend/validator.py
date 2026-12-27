def validate_patch(original_text, old_instruction, new_instruction):
    """
    Validate a proposed instruction replacement
    without modifying the original repository.
    """

    if not old_instruction:
        return {
            "valid": False,
            "reason": "Original instruction cannot be empty"
        }

    occurrences = original_text.count(old_instruction)

    if occurrences == 0:
        return {
            "valid": False,
            "reason": "Original instruction not found"
        }

    if occurrences > 1:
        return {
            "valid": False,
            "reason": "Original instruction appears multiple times"
        }

    if not new_instruction.strip():
        return {
            "valid": False,
            "reason": "Replacement instruction cannot be empty"
        }

    modified_text = original_text.replace(
        old_instruction,
        new_instruction,
        1
    )

    return {
        "valid": True,
        "reason": "Patch can be applied safely at the specified location",
        "modified_text": modified_text
    }