# modules/password.py
from zxcvbn import zxcvbn

def check_password_strength(password: str) -> dict:
    """
    Returns zxcvbn result including score (0-4) and crack times.
    """
    try:
        res = zxcvbn(password)
    except Exception as e:
        return {"error": str(e)}
    return {
        "score": res.get("score"),
        "feedback": res.get("feedback"),
        "crack_times": res.get("crack_times_display"),
        "guesses": res.get("guesses")
    }
