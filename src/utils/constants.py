PAGINATION = {"DEFAULT_PAGE": 1, "DEFAULT_LIMIT": 10, "MAX_LIMIT": 100}
UPLOAD = {
    "MAX_FILE_SIZE": 5 * 1024 * 1024,
    "ALLOWED_FILE_TYPES": ["image/jpeg", "image/png", "image/gif", "application/pdf"],
}
RATE_LIMIT = {"WINDOW_MS": 15 * 60 * 1000, "MAX_REQUESTS": 100}
