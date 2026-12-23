"""Compare the public Modrinth listing with the repository, or apply an authorized edit."""

import http.client
import json

from store_page import AGENT, COPY, get_json, project_token, run_cli


def update_project(path, changes):
    headers = {"Authorization": project_token("MODRINTH_TOKEN"), "Content-Type": "application/json", "User-Agent": AGENT}
    # Send credentials only to Modrinth. Never redirect or retry a write.
    conn = http.client.HTTPSConnection("api.modrinth.com", timeout=30)
    try:
        conn.request("PATCH", path, json.dumps(changes).encode("utf-8"), headers)
        response = conn.getresponse()
        if response.status != 204:
            raise RuntimeError(f"Modrinth project update returned HTTP {response.status}")
    finally:
        conn.close()


def sync(target, page, apply=False):
    project, slug = target.modrinth, target.mr_slug
    path = f"/v2/project/{project}"
    desired = {"description": page.summary, "body": page.body}

    def differences():
        live = get_json("api.modrinth.com", path, {}, fresh=apply)
        if (not isinstance(live, dict) or live.get("id") != project or live.get("slug") != slug
                or live.get("title") != target.title or live.get("project_type") != "mod"):
            raise ValueError("Modrinth project ID or slug does not match this repository")
        if not all(isinstance(live.get(key), str) and live[key].strip() for key in desired):
            raise ValueError("Missing Modrinth summary or description")
        return {key: value for key, value in desired.items() if live[key] != value}

    changes = differences()
    if changes:
        fields = ["summary" if key == "description" else key for key in changes]
        print(f"Modrinth {target.title} ({project}) differs in {', '.join(fields)}")
        if not apply:
            return 1
        update_project(path, changes)
        if differences():
            raise RuntimeError("Public text still differs after the update. Check again before retrying.")
    print(f"Modrinth {target.title} ({project}) summary and body match {COPY.name}")
    return 0


if __name__ == "__main__":
    run_cli(sync, __doc__)
