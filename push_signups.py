#!/usr/bin/env python3
"""Phone alerts for Elena and Patrick when someone signs up, changes or cancels.

Compares the sign-ups with the last run and sends one alert per phone that turned alerts on in Family.
Phones are listed in family/main/misc/push_*. What was already sent, and the signing key, are kept in
server/push, which no app user can open (firestore.rules doesn't mention it, so it is closed to everyone).
THIS REPOSITORY AND ITS LOGS ARE PUBLIC: never print a name, a sign-up, a phone's address or a key.
Needs the FIREBASE_KEY secret and pywebpush.
"""
import base64, json, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
from build_ics import CATS
from fetch_firestore import coll, val
from private_calendar import Quiet, send, token

APP = "https://thepatrickreardon-sys.github.io"  # who is sending, as phone alert services require


def signups(people, today):
    """id -> [who, what, date, start, length, owner]; same wording as whatOf() in index.html."""
    out = {}
    for p in people:
        for i in p["data"].get("items") or []:
            if not i.get("id") or (i.get("date") or "") < today:
                continue
            if i.get("kind") == "meal":
                what = (i.get("mealType") or "meal").capitalize() + (": " + i["dish"] if i.get("dish") else "")
            else:
                what = i.get("title") or CATS.get(i.get("cat"), "Help")
            out[i["id"]] = [p["data"].get("name") or "A helper", what, i["date"], i.get("start") or "", int(i.get("dur") or 60), i.get("by") or p["id"]]
    return out


def changes(old, new, today):
    out = [("cancelled", k, v) for k, v in old.items() if k not in new and v[2] >= today]
    for k, v in new.items():
        if k not in old:
            out.append(("signed up", k, v))
        elif old[k][1:5] != v[1:5]:
            out.append(("changed", k, v))
    return sorted(out, key=lambda c: (c[0] != "cancelled", c[2][2], c[2][3]))


def when(d, s):
    t = f"{date.fromisoformat(d):%a, %b} {int(d[8:])}"
    if s:
        h, m = map(int, s.split(":"))
        t += f" at {h % 12 or 12}{f':{m:02d}' if m else ''} {'pm' if h >= 12 else 'am'}"
    return t


def message(ch):
    if len(ch) == 1:
        verb, k, v = ch[0]
        return {"title": f"{v[0]} {verb}", "body": f"{v[1]} · {when(v[2], v[3])}", "tag": "signup-" + k}
    lines = [f"{v[0]} {verb}: {v[1]}, {when(v[2], v[3])}" for verb, k, v in ch[:3]]
    if len(ch) > 3:
        lines.append(f"and {len(ch) - 3} more")
    return {"title": f"{len(ch)} sign-up updates", "body": "\n".join(lines), "tag": "signups"}


def new_key():
    from cryptography.hazmat.primitives.asymmetric import ec
    b = lambda x: base64.urlsafe_b64encode(x).rstrip(b"=").decode()
    n = ec.generate_private_key(ec.SECP256R1())
    q = n.public_key().public_numbers()
    return b(n.private_numbers().private_value.to_bytes(32, "big")), b(b"\x04" + q.x.to_bytes(32, "big") + q.y.to_bytes(32, "big"))


class Db:
    def __init__(self, project, tok):
        self.base, self.tok = f"https://firestore.googleapis.com/v1/projects/{project}/databases/(default)/documents/", tok

    def get(self, path):
        r = send("reading", "GET", self.base + path, self.tok, ok404=True)
        return {k: val(v) for k, v in json.loads(r).get("fields", {}).items()} if r else None

    def set(self, path, doc):
        send("saving", "PATCH", self.base + path, self.tok, {"fields": {k: {"stringValue": v} for k, v in doc.items()}})

    def delete(self, path):
        send("removing an old phone", "DELETE", self.base + path, self.tok, ok404=True)

    def phones(self):
        out, page = [], ""
        while True:
            j = json.loads(send("reading phones", "GET", f"{self.base}family/main/misc?pageSize=300" + (f"&pageToken={page}" if page else ""), self.tok))
            for d in j.get("documents", []):
                i = d["name"].rsplit("/", 1)[1]
                if i.startswith("push_"):
                    out.append((i, {k: val(v) for k, v in d.get("fields", {}).items()}))
            page = j.get("nextPageToken")
            if not page:
                return out


def deliver(sub, msg, private):
    """True if sent, False if this phone is gone for good. Anything else is an error worth retrying."""
    from pywebpush import WebPushException, webpush
    try:
        webpush(json.loads(sub), json.dumps(msg), vapid_private_key=private, vapid_claims={"sub": APP}, ttl=86400, timeout=30)
        return True
    except WebPushException as e:
        code = getattr(e.response, "status_code", None)
        if code in (404, 410):
            return False
        raise Quiet(f"a phone couldn't be reached ({code or 'no answer'})") from None


def run(db, people, today, deliver=deliver):
    st = db.get("server/push")
    if not st or not st.get("private"):
        private, public = new_key()
        st = {"private": private, "public": public}
    if (db.get("family/main/misc/pushkey") or {}).get("pub") != st["public"]:
        db.set("server/push", st)
        db.set("family/main/misc/pushkey", {"pub": st["public"]})
    new = signups(people, today)
    first = "items" not in st
    ch = [] if first else changes(json.loads(st["items"]), new, today)
    sent = failed = 0
    if ch:
        for i, ph in db.phones():
            mine = [c for c in ch if c[2][5] != ph.get("uid")]  # no alert about your own sign-up
            if not mine:
                continue
            try:
                if deliver(ph["sub"], message(mine), st["private"]):
                    sent += 1
                else:
                    db.delete("family/main/misc/" + i)
            except Exception:
                failed += 1
    # If every phone failed, leave the list alone so the next run tries again.
    if first or (ch and (sent or not failed)) or (not ch and json.loads(st["items"]) != new):
        db.set("server/push", {**st, "items": json.dumps(new)})
    return len(ch), sent, failed


def main():
    raw = os.environ.get("FIREBASE_KEY", "").strip()
    if not raw:
        print("Phone alerts aren't switched on (no FIREBASE_KEY)."); return
    key = json.loads(raw)
    n, sent, failed = run(Db(key["project_id"], token(key)), coll("people"), datetime.now(ZoneInfo("America/New_York")).date().isoformat())
    print(f"Phone alerts: {n} updates, {sent} sent, {failed} failed.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except Quiet as e:
        print("Phone alerts:", e); sys.exit(1)
    except Exception as e:  # details could hold private text, so only the kind of error is shown
        print("Phone alerts: unexpected", type(e).__name__); sys.exit(1)
