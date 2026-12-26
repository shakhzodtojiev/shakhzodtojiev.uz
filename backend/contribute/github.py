"""Reads public issues from GitHub. No key is needed: 60 requests an hour are enough here."""

import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"
TIMEOUT = 15


class Limited(Exception):
    """GitHub asks to come back later."""


def get(path, **params):
    """The answer, or None when there is no such page any more."""
    address = f"{API}{path}" + (f"?{urlencode(params)}" if params else "")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "open-source-tasks"}
    try:
        with urlopen(Request(address, headers=headers), timeout=TIMEOUT) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code in (403, 429):
            raise Limited from error
        if error.code in (404, 410):
            return None
        raise


def issue(repository, number):
    return get(f"/repos/{repository}/issues/{number}")


def search(label):
    found = get("/search/issues", q=f'label:"{label}" is:open is:issue no:assignee uzbek', sort="updated", per_page=50)
    return found["items"] if found else []
