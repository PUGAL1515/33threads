# get_token.py → JUST RUN THIS FILE (easiest way)

import requests
import json

# ←←←←← YOUR SHIPROCKET LOGIN (CHANGE ONLY THESE 2 LINES) ←←←←←
email = "info.sadhasiva@gmail.com"
password = "xDj@XrJH3!ZYEsBH&M4iU7VbgoNIz&2e"
# ←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←

url = "https://apiv2.shiprocket.in/v1/external/auth/login"

payload = {
    "email": "info.sadhasiva@gmail.com",
    "password": "xDj@XrJH3!ZYEsBH&M4iU7VbgoNIz&2e"
}

print("Getting fresh token from Shiprocket...")
response = requests.post(url, json=payload)

if response.status_code == 200:
    token = response.json().get("token")
    print("\nSUCCESS! YOUR FRESH TOKEN IS:\n")
    print(token)
    print("\nCopy this token and paste in your settings.py → SHIPROCKET_TOKEN = \"paste-here\"")
else:
    print("Failed! Check email/password")
    print(response.json())