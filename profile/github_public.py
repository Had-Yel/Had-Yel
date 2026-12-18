"""Fontes públicas do GitHub usadas para limitar a coleta à conta do perfil."""

import json
import re
from datetime import date, timedelta
from html.parser import HTMLParser
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


def fetch(url, token=None):
    headers = {"User-Agent": "Had-Yel-profile", "Accept-Language": "en-US"}
    if url.startswith(API + "/"):
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return response.read().decode("utf-8")


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tooltips = {}
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and attrs.get("data-date") and attrs.get("id"):
            self.cells[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        elif tag == "tool-tip":
            self.active = attrs.get("for")
            self.parts = []

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.active:
            match = re.match(r"(No|[\d,]+) contributions?\b", "".join(self.parts).strip())
            if match:
                value = match[1]
                self.tooltips[self.active] = 0 if value == "No" else int(value.replace(",", ""))
            self.active = None


def contributions(user, start, end):
    days = {}
    for year in range(start.year, end.year + 1):
        query = urlencode({"from": date(year, 1, 1), "to": date(year, 12, 31)})
        parser = Calendar()
        parser.feed(fetch(f"https://github.com/users/{quote(user, safe='')}/contributions?{query}"))
        days.update({day: parser.tooltips[cell] for cell, day in parser.cells.items()
                     if day.year == year and start <= day <= end and cell in parser.tooltips})
    if len(days) != (end - start).days + 1:
        raise ValueError("O calendário público veio incompleto. O SVG anterior foi preservado.")
    return dict(sorted(days.items()))


def weeks(days):
    grouped = {}
    for day, count in days.items():
        sunday = day - timedelta(days=(day.weekday() + 1) % 7)
        grouped.setdefault(sunday, []).append((day.isoformat(), count))
    return list(grouped.values())


def public_repos(user, token):
    login = quote(user, safe="")
    page = 1
    while True:
        url = f"{API}/users/{login}/repos?type=owner&per_page=100&page={page}"
        repos = json.loads(fetch(url, token))
        for repo in repos:
            if not repo["private"] and repo["owner"]["login"].casefold() == user.casefold():
                yield repo
        if len(repos) < 100:
            return
        page += 1
