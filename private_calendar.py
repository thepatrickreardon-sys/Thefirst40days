#!/usr/bin/env python3
"""Private Family calendar for Elena's and Patrick's phones.

Reads the private Family plans, builds one calendar file and puts it on Firebase Hosting at an
unguessable address. That address is kept only in the private Family area (family/main/misc/calfeed).
THIS REPOSITORY AND ITS LOGS ARE PUBLIC: never print an address, a title or a server reply here,
and never write any of this into the repository. Needs the FIREBASE_KEY secret.
"""
import base64, gzip, hashlib, json, os, secrets, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from build_ics import VTZ, esc, fold, stamp
from fetch_firestore import val

BACK, AHEAD = 30, 200


class Quiet(Exception):
    """An error that is safe to show in a public log."""


# ---------- Google ----------
def token(key):
    b = lambda x: base64.urlsafe_b64encode(x).rstrip(b"=")
    now = int(time.time())
    msg = b(b'{"alg":"RS256","typ":"JWT"}') + b"." + b(json.dumps({
        "iss": key["client_email"], "scope": "https://www.googleapis.com/auth/cloud-platform",
        "aud": "https://oauth2.googleapis.com/token", "iat": now, "exp": now + 3600}).encode())
    fd, path = tempfile.mkstemp()
    try:
        os.write(fd, key["private_key"].encode()); os.close(fd)
        sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", path], input=msg, capture_output=True, check=True).stdout
    finally:
        os.unlink(path)
    body = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": (msg + b"." + b(sig)).decode()}).encode()
    return json.loads(send("sign in", "POST", "https://oauth2.googleapis.com/token", None, body, "application/x-www-form-urlencoded"))["access_token"]


def send(what, method, url, tok, body=None, ctype="application/json", ok404=False):
    if isinstance(body, (dict, list)):
        body = json.dumps(body).encode()
    req = urllib.request.Request(url, data=body, method=method, headers={"Content-Type": ctype})
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if ok404 and e.code == 404:
            return None
        raise Quiet(f"{what} failed ({e.code})") from None
    except urllib.error.URLError:
        raise Quiet(f"{what} failed (no connection)") from None


class Store:
    def __init__(self, project, tok):
        self.base, self.tok = f"https://firestore.googleapis.com/v1/projects/{project}/databases/(default)/documents/family/main/", tok

    def coll(self, name):
        out, page = {}, ""
        while True:
            j = json.loads(send("reading Family", "GET", f"{self.base}{name}?pageSize=300" + (f"&pageToken={urllib.parse.quote(page)}" if page else ""), self.tok))
            for d in j.get("documents", []):
                out[d["name"].rsplit("/", 1)[1]] = {k: val(v) for k, v in d.get("fields", {}).items()}
            page = j.get("nextPageToken")
            if not page:
                return out

    def feed(self):
        r = send("reading Family", "GET", self.base + "misc/calfeed", self.tok, ok404=True)
        return {k: val(v) for k, v in json.loads(r).get("fields", {}).items()} if r else {}

    def save(self, doc):
        f = {k: ({"integerValue": str(v)} if isinstance(v, int) else {"stringValue": v}) for k, v in doc.items()}
        send("saving the link", "PATCH", self.base + "misc/calfeed", self.tok, {"fields": f})


def publish(project, tok, path, body):
    api = "https://firebasehosting.googleapis.com/v1beta1/"
    sites = json.loads(send("checking hosting", "GET", f"{api}projects/{project}/sites", tok)).get("sites", [])
    site = next((s for s in sites if s.get("type") == "DEFAULT_SITE"), None)
    if not site:
        site = json.loads(send("setting up hosting", "POST", f"{api}projects/{project}/sites?siteId={project}", tok, {}))
    sid = site["name"].rsplit("/", 1)[1]
    head = {"Cache-Control": "no-cache, max-age=0", "X-Robots-Tag": "noindex, nofollow"}
    ver = json.loads(send("starting the update", "POST", f"{api}sites/{sid}/versions", tok, {"config": {"headers": [
        {"glob": "**", "headers": head}, {"glob": "**/*.ics", "headers": {**head, "Content-Type": "text/calendar; charset=utf-8"}}]}}))["name"]
    blank = b"<!doctype html><meta name=robots content=noindex><title>Nothing here</title>"
    files = {p: gzip.compress(b, mtime=0) for p, b in {path: body.encode(), "/index.html": blank}.items()}
    sha = {p: hashlib.sha256(z).hexdigest() for p, z in files.items()}
    need = json.loads(send("preparing the upload", "POST", f"{api}{ver}:populateFiles", tok, {"files": sha}))
    for p, h in sha.items():
        if h in need.get("uploadRequiredHashes", []):
            send("uploading", "POST", f"{need['uploadUrl']}/{h}", tok, files[p], "application/octet-stream")
    send("finishing the upload", "PATCH", f"{api}{ver}?update_mask=status", tok, {"status": "FINALIZED"})
    send("going live", "POST", f"{api}sites/{sid}/releases?versionName={ver}", tok, {})
    return f"https://{sid}.web.app{path}"


# ---------- plans (same rules as occs() in family.html) ----------
D = date.fromisoformat
dow = lambda d: (d.weekday() + 1) % 7            # Sunday = 0, like the app
week = lambda d: d - timedelta(days=d.weekday())  # weeks start Monday, like the app


def is_on(ev, d):
    r = ev.get("recur")
    if not r:
        return ev.get("date") == d.isoformat()
    s = d.isoformat()
    if s < r["start"] or (r.get("until") and s > r["until"]) or dow(d) not in (r.get("days") or []):
        return False
    if int(r.get("every") or 1) > 1 and ((week(d) - week(D(r["start"]))).days // 7) % int(r["every"]):
        return False
    return s not in (ev.get("skips") or [])


def plans(events, occ, today):
    """Every single plan between BACK days ago and AHEAD days ahead, with that day's own changes applied."""
    lo, hi = today - timedelta(days=BACK), today + timedelta(days=AHEAD)
    fields, out = ("title", "start", "end", "place", "owner", "kind", "label"), []

    def add(i, ev, orig, x, day):
        if not x.get("skip"):
            out.append({**{f: x[f] if f in x else ev.get(f) for f in fields}, "k": f"{i}~{orig}", "day": day, "ev": ev})
    for i, ev in events.items():
        days = [lo + timedelta(days=n) for n in range((hi - lo).days + 1)] if ev.get("recur") else ([D(ev["date"])] if ev.get("date") else [])
        for d in days:
            if lo <= d <= hi and is_on(ev, d):
                x = occ.get(f"{i}~{d}") or {}
                if not x.get("date") or x["date"] == d.isoformat():
                    add(i, ev, d.isoformat(), x, d)
    for x in occ.values():
        if x.get("date") and x["date"] != x.get("orig") and lo <= D(x["date"]) <= hi:
            ev = events.get(x.get("ev"))
            if ev and is_on(ev, D(x["orig"])):
                add(x["ev"], ev, x["orig"], x, D(x["date"]))
    return sorted(out, key=lambda o: (o["day"], o["start"] or "", o["k"]))


mins = lambda t: int(t[:2]) * 60 + int(t[3:5])


def alarm(rem, allday, start, title):
    if rem in (None, ""):
        return []
    if rem == "am":
        t = "PT8H" if allday else f"-PT{max(0, mins(start) - 480)}M"
    elif allday:
        t = f"-PT{int(rem) - 480}M" if int(rem) >= 1440 else "PT8H"
    else:
        t = f"-PT{int(rem)}M"
    return ["BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(title), "TRIGGER:" + t, "END:VALARM"]


def vevent(uid, title, day, start, end, flex, place, desc, rem):
    if not start:
        when = [f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}", "TRANSP:TRANSPARENT"]
    else:
        a = datetime.combine(day, datetime.min.time()) + timedelta(minutes=mins(start))
        b = datetime.combine(day, datetime.min.time()) + timedelta(minutes=mins(end)) if end else a + timedelta(minutes=60 if flex else 30)
        if b <= a:
            b += timedelta(days=1)
        when = [f"DTSTART;TZID=America/New_York:{stamp(a)}", f"DTEND;TZID=America/New_York:{stamp(b)}"]
    return ["BEGIN:VEVENT", f"UID:{uid}@family.first40days", "DTSTAMP:@@", "SUMMARY:" + esc(title), *when,
            *(["LOCATION:" + esc(place)] if place else []), *(["DESCRIPTION:" + esc(desc)] if desc else []),
            *alarm(rem, not start, start, title), "END:VEVENT"]


def calendar(events, occ, people, tasks, today):
    name = lambda p: (people.get(p) or {}).get("nick") or (people.get(p) or {}).get("name") or ""
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//The First 40 Days//Family//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:Family", "X-WR-TIMEZONE:America/New_York", "REFRESH-INTERVAL;VALUE=DURATION:PT30M", "X-PUBLISHED-TTL:PT30M", *VTZ]
    n = 0
    for o in plans(events, occ, today):
        ev = o["ev"]
        who = name(o["owner"]) if o["owner"] else ("" if ev.get("solo") else "needs someone")
        forr = ", ".join(x for x in map(name, ev.get("who") or []) if x)
        title = (o["title"] or "Plan") + (f" · {who}" if who else "")
        desc = "\n".join(x for x in ["For: " + forr if forr else "", o["label"] or "", ev.get("detail") or ""] if x)
        L += vevent(o["k"], title, o["day"], "" if o["kind"] == "allday" else o["start"] or "", o["end"] or "", o["kind"] == "flex", o["place"], desc, ev.get("remind"))
        n += 1
    for i, t in sorted(tasks.items()):
        if t.get("due") and not t.get("done") and today - timedelta(days=BACK) <= D(t["due"]) <= today + timedelta(days=AHEAD):
            who = name(t.get("owner"))
            L += vevent("task-" + i, "To do: " + (t.get("t") or "Task") + (f" · {who}" if who else ""), D(t["due"]), "", "", False, "", "", t.get("remind"))
            n += 1
    return "\r\n".join(fold(x) for x in L + ["END:VCALENDAR"]) + "\r\n", n


def main():
    raw = os.environ.get("FIREBASE_KEY", "").strip()
    if not raw:
        print("Private calendar isn't switched on (no FIREBASE_KEY)."); return
    try:
        key = json.loads(raw); project = key["project_id"]; key["private_key"], key["client_email"]
    except Exception:
        raise Quiet("FIREBASE_KEY isn't the whole key file. Paste everything, from { to }.") from None
    tok = token(key); st = Store(project, tok); feed = st.feed()
    today = (datetime.now(timezone.utc) - timedelta(hours=5)).date()
    body, n = calendar(st.coll("events"), st.coll("occ"), st.coll("people"), st.coll("tasks"), today)
    h = hashlib.sha256(body.encode()).hexdigest()
    if feed.get("hash") == h and feed.get("url"):
        print("Private calendar: no changes."); return
    path = feed.get("path") or f"/c/{secrets.token_hex(20)}/family.ics"
    url = publish(project, tok, path, body.replace("DTSTAMP:@@", datetime.now(timezone.utc).strftime("DTSTAMP:%Y%m%dT%H%M%SZ")))
    st.save({"path": path, "url": url, "hash": h, "at": int(time.time() * 1000), "n": n})
    print("Private calendar updated.")


if __name__ == "__main__":
    try:
        main()
    except Quiet as e:
        print("Private calendar:", e); sys.exit(1)
    except Exception as e:  # details could hold private text, so only the kind of error is shown
        print("Private calendar: unexpected", type(e).__name__); sys.exit(1)
