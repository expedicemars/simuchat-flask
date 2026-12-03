import socket
from datetime import datetime
from zoneinfo import ZoneInfo


CZECH_TIMEZONE = ZoneInfo("Europe/Prague")


def get_ip():
    try:
        # Create a socket object and connect to an external server
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # Using a well-known external server (Google's public DNS)
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception as e:
        print(f"Error getting local IP: {e}")
        return "127.0.0.1"  # Default to localhost if there's an error
    
    
def czech_now() -> datetime:
    return datetime.now(CZECH_TIMEZONE).replace(tzinfo=None)


def pretty_cas_zpravy(time: datetime | None = None) -> str:
    datetime_zpravy = time or datetime.now(CZECH_TIMEZONE)
    if datetime_zpravy.tzinfo is None:
        datetime_zpravy = datetime_zpravy.replace(tzinfo=CZECH_TIMEZONE)
    else:
        datetime_zpravy = datetime_zpravy.astimezone(CZECH_TIMEZONE)
    return datetime_zpravy.strftime("%H:%M:%S")
