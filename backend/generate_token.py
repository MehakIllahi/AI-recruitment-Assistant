"""
Run this once, directly (not through uvicorn), to generate
credentials/token.json:

    python generate_token.py

Requires credentials/credentials.json to already exist (downloaded from
Google Cloud Console -> APIs & Services -> Credentials -> OAuth client ID,
type "Desktop app").

It opens a browser window, asks you to sign in with the Google account
you want the app to send calendar invites / create Meet links as, and
saves the resulting token to credentials/token.json. Re-run it if that
file is ever deleted or the refresh token gets revoked.
"""

from services.calendar_service import authenticate

if __name__ == "__main__":
    authenticate()
    print("Success — credentials/token.json has been created.")
