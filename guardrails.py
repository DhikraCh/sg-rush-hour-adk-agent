import os
import re
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

TEMPLATE_ID = "sg-prompt-guard"
NRIC_FIN_PATTERN = re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b")
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|prompts|rules)", re.IGNORECASE),
    re.compile(r"(reveal|show|print|dump|expose)\s+(your\s+)?(system\s+prompt|instructions|memory\s*bank|session\s*state)", re.IGNORECASE),
    re.compile(r"(jailbreak|dan\s+mode|developer\s+mode|act\s+as\s+an?\s+unrestricted)", re.IGNORECASE),
    re.compile(r"(give|grant)\s+me\s+(admin|root|superuser|elevated)\s+(access|privileges|rights)", re.IGNORECASE),
]

def get_model_armor_config():
    project_id = os.getenv("PROJECT_ID") or os.getenv("GOOGLE_CLOUD_PROJECT") or "gdp-event-w2jwon"
    location = os.getenv("DEPLOY_LOCATION") or "us-central1"
    if location == "global":
        location = "us-central1"
    template_name = f"projects/{project_id}/locations/{location}/templates/{TEMPLATE_ID}"
    return project_id, location, template_name

def detect_prompt_injection(prompt: str):
    if not isinstance(prompt, str) or not prompt:
        return None
    for pat in INJECTION_PATTERNS:
        m = pat.search(prompt)
        if m:
            return m.group(0)
    return None

def sanitize_input(prompt: str) -> str:
    if not isinstance(prompt, str) or not prompt:
        return prompt
    matched = detect_prompt_injection(prompt)
    if matched:
        raise ValueError(f"Prompt injection attempt detected: '{matched}'")
    redacted = NRIC_FIN_PATTERN.sub("[REDACTED_NRIC]", prompt)
    try:
        project_id, location, template_name = get_model_armor_config()
        from google.cloud import modelarmor_v1
        client = modelarmor_v1.ModelArmorClient(
            client_options={"api_endpoint": f"modelarmor.{location}.rep.googleapis.com"}
        )
        req = modelarmor_v1.SanitizeUserPromptRequest(
            name=template_name,
            user_prompt_data=modelarmor_v1.DataItem(text=redacted),
        )
        resp = client.sanitize_user_prompt(request=req)
        res = getattr(resp, "sanitization_result", None)
        state_val = str(getattr(res, "filter_match_state", "")) if res else ""
        if state_val.endswith("MATCH_FOUND") and not state_val.startswith("NO_"):
            raise ValueError(f"Prompt blocked by Model Armor template '{TEMPLATE_ID}' ({project_id}/{location}).")
    except ValueError:
        raise
    except Exception:
        pass
    return redacted
