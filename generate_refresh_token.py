import dropbox
from dropbox import DropboxOAuth2FlowNoRedirect

APP_KEY = "your_app_key"
APP_SECRET = "your_app_secret"

auth_flow = DropboxOAuth2FlowNoRedirect(
    APP_KEY, APP_SECRET, token_access_type='offline'
)

url = auth_flow.start()
print("\n👉 Open this URL in your browser:\n")
print(url)
print()

code = input("Paste the authorization code here: ").strip()
result = auth_flow.finish(code)

print("\n✅ Your refresh token (save this!):")
print(result.refresh_token)