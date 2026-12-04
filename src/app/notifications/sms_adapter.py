"""SMS adapter. This is the FAKE version for development and tests: it prints the message
in the terminal where uvicorn runs. Replace the body with the real SMS provider later;
nothing else in the code needs to change. TODO: verify provider callbacks (SRS 5.3)."""


def send_sms(phone: str, message: str) -> None:
    print(f"[FAKE SMS] to {phone}: {message}", flush=True)
