from instagrapi import Client
from src import config, helpers

def login():
    """Login function using session.json if available."""
    print("   Initializing login...")
    api = Client()
    api.delay_range = [5, 10]
    helpers.load_all_config()

    if config.SESSION_FILE.exists():
        print("   Logging with previous session...")
        api.load_settings(str(config.SESSION_FILE))
    else:
        print("   Logging with username and password...")
    api.login(config.USERNAME, config.PASSWORD)
    api.dump_settings(str(config.SESSION_FILE))
    api.get_timeline_feed()
    print("   Logged in successfully.")
    return api
