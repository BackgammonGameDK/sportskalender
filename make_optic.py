import os
from datetime import datetime, timedelta, timezone
import requests
from icalendar import Calendar, Event

HOLD_ID = 130157  # OpTic Texas hos PandaScore
DAGE_TILBAGE = 30  # så længe bliver spillede kampe liggende i kalenderen
AFLYST = {"canceled", "postponed"}
token = os.environ["PS_TOKEN"]


def hent(slags, **ekstra):
    svar = requests.get(f"https://api.pandascore.co/codmw/matches/{slags}",
                        headers={"Authorization": f"Bearer {token}"},
                        params={"filter[opponent_id]": HOLD_ID, "per_page": 100, **ekstra},
                        timeout=30)
    svar.raise_for_status()
    return svar.json()


def navn(obj):
    return (obj or {}).get("name")


graense = datetime.now(timezone.utc) - timedelta(days=DAGE_TILBAGE)
spillede = [k for k in hent("past", sort="-begin_at") if k.get("status") not in AFLYST]

# Samme kamp kan være med i flere svar, så vi samler dem på id
kampe = {k["id"]: k for k in spillede + hent("running") + hent("upcoming")}.values()

kal = Calendar()
kal.add("prodid", "-//Sportskalender//DA")
kal.add("version", "2.0")
kal.add("x-wr-calname", "OpTic Texas")

antal = 0
for kamp in kampe:
    tid = kamp.get("scheduled_at") or kamp.get("begin_at")
    if not tid:
        continue  # intet tidspunkt endnu
    start = datetime.fromisoformat(tid)
    if start < graense:
        continue  # for gammel
    hold = [navn(o.get("opponent")) or "TBD" for o in kamp.get("opponents", [])]
    while len(hold) < 2:
        hold.append("TBD")
    turnering = " – ".join(x for x in [navn(kamp.get("league")),
                                       navn(kamp.get("serie")),
                                       navn(kamp.get("tournament"))] if x)
    e = Event()
    e.add("uid", f"ps-{kamp['id']}@sportskalender")
    e.add("summary", f"{hold[0]} vs {hold[1]}")
    e.add("dtstart", start)
    e.add("dtend", start + timedelta(hours=2))
    e.add("dtstamp", datetime.now(timezone.utc))
    e.add("description", f"{turnering}\nBo{kamp.get('number_of_games')}\nData: PandaScore")
    kal.add_component(e)
    antal += 1

os.makedirs("docs", exist_ok=True)
with open("docs/optic.ics", "wb") as f:
    f.write(kal.to_ical())
print(f"Skrev {antal} kampe til docs/optic.ics")
