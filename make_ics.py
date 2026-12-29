import os
from datetime import datetime, timedelta, timezone
import requests
from icalendar import Calendar, Event

DAGE_TILBAGE = 30  # så længe bliver spillede kampe liggende i kalenderen
AFLYST = {"POSTPONED", "CANCELLED"}
token = os.environ["FD_TOKEN"]
url = "https://api.football-data.org/v4/teams/64/matches"


def hent(params):
    svar = requests.get(url, headers={"X-Auth-Token": token},
                        params=params, timeout=30)
    svar.raise_for_status()
    return svar.json()["matches"]


nu = datetime.now(timezone.utc)
seneste = hent({"dateFrom": (nu - timedelta(days=DAGE_TILBAGE)).date().isoformat(),
                "dateTo": (nu + timedelta(days=1)).date().isoformat()})
kommende = hent({"status": "SCHEDULED"})

# Samme kamp kan være med i begge svar, så vi samler dem på id
samlet = {k["id"]: k for k in seneste if k["status"] not in AFLYST}
samlet.update({k["id"]: k for k in kommende})
kampe = sorted(samlet.values(), key=lambda k: k["utcDate"])

kal = Calendar()
kal.add("prodid", "-//Sportskalender//DA")
kal.add("version", "2.0")
kal.add("x-wr-calname", "Liverpool")

for kamp in kampe:
    start = datetime.fromisoformat(kamp["utcDate"])
    e = Event()
    e.add("uid", f"fd-{kamp['id']}@sportskalender")
    e.add("summary", f"{kamp['homeTeam']['shortName']} - {kamp['awayTeam']['shortName']}")
    e.add("dtstart", start)
    e.add("dtend", start + timedelta(hours=2))
    e.add("dtstamp", datetime.now(timezone.utc))
    e.add("description", kamp["competition"]["name"]
          + "\nFootball data provided by the Football-Data.org API")
    kal.add_component(e)

os.makedirs("docs", exist_ok=True)
with open("docs/liverpool.ics", "wb") as f:
    f.write(kal.to_ical())
print(f"Skrev {len(kampe)} kampe til docs/liverpool.ics")
