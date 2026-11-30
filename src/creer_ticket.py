import os

import requests
from dotenv import load_dotenv

load_dotenv()

cloud_id = os.environ["JSM_CLOUD_ID"]
api_key = os.environ["JSM_API_TOKEN"]

base_url = f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/servicedeskapi/request"

corps = {"serviceDeskId": "3", "requestTypeId": "14", "requestFieldValues": {"summary": "Test POST Question : c'est quoi la 13e rente ?"}}

headers = {"Authorization": f"Bearer {api_key}"}

reponse = requests.post(base_url, headers=headers, json=corps)

print(reponse.status_code)
print(reponse.text)
