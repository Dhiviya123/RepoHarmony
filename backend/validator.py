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
def validate_repository_patch(
    repository_files,
    target_file,
    old_instruction,
    new_instruction,
    evidence_status
):
    """
    Validate a proposed instruction patch without
    modifying the original repository.
    """

    # Check whether target file exists
    if target_file not in repository_files:
        return {
            "valid": False,
            "reason": "Target file does not exist"
        }

    # Check evidence status
    if evidence_status not in [
        "supported",
        "partially_supported"
    ]:
        return {
            "valid": False,
            "reason": "Insufficient evidence for correction"
        }

    original_text = repository_files[target_file]

    # Validate original instruction
    if not old_instruction:
        return {
            "valid": False,
            "reason": "Original instruction is empty"
        }

    if original_text.count(old_instruction) != 1:
        return {
            "valid": False,
            "reason": "Original instruction is missing or ambiguous"
        }

    # Validate replacement
    if not new_instruction.strip():
        return {
            "valid": False,
            "reason": "Replacement instruction is empty"
        }

    modified_text = original_text.replace(
        old_instruction,
        new_instruction,
        1
    )

    # Ensure unrelated text remains unchanged
    before, after = original_text.split(
        old_instruction,
        1
    )

    if modified_text != before + new_instruction + after:
        return {
            "valid": False,
            "reason": "Unrelated instructions were modified"
        }

    return {
        "valid": True,
        "reason": "Patch passed static validation",
        "target_file": target_file,
        "modified_text": modified_text
    }
