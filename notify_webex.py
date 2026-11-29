import os
import sys
import requests

def send_webex(status, vuln_count=0):
    token = os.getenv("WEBEX_BOT_TOKEN")
    room_id = os.getenv("WEBEX_ROOM_ID")
    
    if not token or not room_id:
        print("Missing Webex credentials")
        return

    emoji = "✅" if status == "success" else "❌"
    message = f"""{emoji} **Secure Pipeline {status.upper()}**

Trivy High/Critical vulnerabilities: {vuln_count}
Deployment: {"Allowed" if status == "success" else "Blocked"}
"""

    url = "https://webexapis.com/v1/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {"roomId": room_id, "markdown": message.strip()}

    response = requests.post(url, headers=headers, json=payload)
    print(f"Webex status: {response.status_code}")

if __name__ == "__main__":
    status = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    vuln_count = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    send_webex(status, vuln_count)
