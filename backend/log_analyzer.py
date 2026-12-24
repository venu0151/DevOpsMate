import re

def analyze_log(log):
    normalized_log=log.lower()
    if "critical" in normalized_log:
        log_level = "CRITICAL"
    elif "error" in normalized_log:
        log_level = "ERROR"
    elif "warning" in normalized_log:
        log_level = "WARNING"
    elif "info" in normalized_log:
        log_level = "INFO"
    elif "debug" in normalized_log:
        log_level = "DEBUG"
    else:
        log_level = "UNKNOWN"
    match = re.search(
    r"(?:DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+(.*)",
    log,
    re.IGNORECASE
    )
    if match:
        actual_message = match.group(1)
    else:
        actual_message = log
    actual_message = re.sub(r"^\S+\.py:\d+\s*", "", actual_message)

    error_codes = re.findall(
        r"ERROR\s+(\d+)", log, re.IGNORECASE
    )

    if "modulenotfoundError" in normalized_log:
        message = "A required Python module is missing. Try installing it."

    elif "database connection failed" in normalized_log:
        message = "Unable to connect to the database. Check your database connection settings."

    elif "timeout" in normalized_log:
        message = "A timeout issue was detected. Check server response time and connectivity."

    else:
        message = "Unknown error. Further investigation is required."
    return {
    "error_codes": error_codes,
    "message": message,
    "log_level": log_level,
    "actual_message": actual_message
    }