from backend.validator import validate_patch

original = """
Run tests using unittest.
Use Python 3.11.
"""

result = validate_patch(
    original_text=original,
    old_instruction="Run tests using unittest.",
    new_instruction="Run tests using pytest."
)

print(result)