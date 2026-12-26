import io
import stat
import zipfile

INSTRUCTION_FILES = {
    "AGENTS.md",
    "CLAUDE.md",
    ".github/copilot-instructions.md"
}

MAX_ZIP_SIZE = 10 * 1024 * 1024
MAX_FILES = 500
MAX_TOTAL_SIZE = 25 * 1024 * 1024
MAX_FILE_SIZE = 1024 * 1024


def extract_instructions(zip_bytes):
    if len(zip_bytes) > MAX_ZIP_SIZE:
        raise ValueError("ZIP file is too large")

    results = []
    seen = set()
    total_size = 0

    try:
        archive = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        raise ValueError("Invalid ZIP file")

    with archive:
        files = archive.infolist()

        if len(files) > MAX_FILES:
            raise ValueError("Too many files")

        for item in files:
            path = item.filename.replace("\\", "/")
            parts = path.split("/")

            if (
                path.startswith("/")
                or ".." in parts
                or any(part == "" for part in parts[:-1])
                or ":" in path
            ):
                raise ValueError("Unsafe ZIP entry path")

            mode = item.external_attr >> 16

            if stat.S_ISLNK(mode):
                raise ValueError("Symbolic links are not allowed")

            if item.is_dir():
                continue

            if path in seen:
                raise ValueError("Duplicate ZIP entry")

            seen.add(path)

            total_size += item.file_size

            if total_size > MAX_TOTAL_SIZE:
                raise ValueError("ZIP contents are too large")

            if item.file_size > MAX_FILE_SIZE:
                continue

            matches = any(
                path == target
                or path.endswith("/" + target)
                for target in INSTRUCTION_FILES
            )

            if matches:
                with archive.open(item) as file:
                    content = file.read(MAX_FILE_SIZE + 1)

                if len(content) > MAX_FILE_SIZE:
                    raise ValueError("Instruction file too large")

                results.append({
                    "path": path,
                    "content": content.decode(
                        "utf-8", errors="replace"
                    )
                })

    return results