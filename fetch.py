import os
import requests

token = os.environ["FD_TOKEN"]
url = "https://api.football-data.org/v4/teams/64/matches"

svar = requests.get(url, headers={"X-Auth-Token": token},
                    params={"status": "SCHEDULED"}, timeout=30)
svar.raise_for_status()
data = svar.json()

for kamp in data["matches"]:
    print(kamp["utcDate"], "|", kamp["competition"]["name"], "|",
          kamp["homeTeam"]["name"], "-", kamp["awayTeam"]["name"])
