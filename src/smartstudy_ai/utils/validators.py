# File validation helpers used before processing an upload

ALLOWED_EXTENSIONS = {"pdf", "pptx"}
MAX_FILE_SIZE_MB = 10


def is_allowed_file(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in ALLOWED_EXTENSIONS


def is_within_size_limit(file_size_bytes: int) -> bool:
    return file_size_bytes <= MAX_FILE_SIZE_MB * 1024 * 1024


def validate_upload(filename: str, file_size_bytes: int):
    if not is_allowed_file(filename):
        return False,
    if not is_within_size_limit(file_size_bytes):
        return False, f"File exceeds the {MAX_FILE_SIZE_MB}MB limit."
    return True, None
