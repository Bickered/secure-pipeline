import os
import sys
import requests

def send_webex(status, vuln_count=0):
    token = os.getenv("YjAxOWUzZWQtNzdjOC00NzE3LTg2YTItNmY3NWExMjNhNWQxNzVjOTJjYWItZjAz_P0A1_aaf8346d-78c8-4729-aa48-8bce15a5c4dc")
    room_id = os.getenv("Y2lzY29zcGFyazovL3VybjpURUFNOnVzLXdlc3QtMl9yL1JPT00vNzVhZTFjZDAtZWI5Ny0xMWYxLWJjZDUtMmZlOGZjZjE1YThi")
    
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