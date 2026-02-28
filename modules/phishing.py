# modules/phishing.py
import os

PHISHING_HTML = os.path.join(os.path.dirname(__file__), "..", "data", "phishing_template.html")

def get_phishing_template() -> str:
    try:
        with open(PHISHING_HTML, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        # fallback simple template
        return """<h3>Bank Alert</h3>
<p>Please <a href='#' id='fake-link'>click here</a> to verify your account.</p>"""
