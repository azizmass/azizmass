"""Rebuilds sample.json: yearly contributions of random active GitHub accounts. Needs GH_TOKEN.
Usage: python3 sample.py [batches]   (each batch is a random point in the user ID range, up to 30 accounts)"""
import datetime as dt, json, os, random, sys, time, urllib.request

QUERY = "query($i:[ID!]!){nodes(ids:$i){... on User{contributionsCollection{contributionCalendar{totalContributions}}}}}"


def call(path, body=None):
    req = urllib.request.Request("https://api.github.com/" + path, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-sample"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


yesterday = dt.date.today() - dt.timedelta(1)
newest = call(f"search/users?q=type:user+created:{yesterday}&per_page=1")["items"][0]["id"]
seen, active = 0, []
for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 65):
    users = call(f"users?since={random.randrange(newest)}&per_page=30")
    ids = [u["node_id"] for u in users if u["type"] == "User"]
    nodes = call("graphql", {"query": QUERY, "variables": {"i": ids}})["data"]["nodes"]
    counts = [n["contributionsCollection"]["contributionCalendar"]["totalContributions"] for n in nodes if n]
    seen += len(counts)
    active += [c for c in counts if c]
    time.sleep(1)  # stays under GitHub's secondary rate limit
json.dump(sorted(active), open("sample.json", "w"))
print(f"{seen} accounts sampled, {len(active)} active")
