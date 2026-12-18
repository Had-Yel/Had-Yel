"""Coleta apenas contagens agregadas e estatísticas de código público."""

import json
import os
import re
import time
from collections import Counter
from datetime import date, timedelta
from functools import lru_cache
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


def get(url, token=None, payload=None):
    headers = {"User-Agent": "portfolio-github-metrics/1.0", "Accept-Language": "en-US"}
    if url.startswith(API + "/"):
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        if token:
            headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    body = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data=body, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                return response.read().decode("utf-8")
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


class PublicCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "td" and attrs.get("data-date") and attrs.get("id"):
            self.cells[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip":
            self.tooltip = attrs.get("for")
            self.content = []

    def handle_data(self, data):
        if self.tooltip:
            self.content.append(data)

    def handle_endtag(self, tag):
        if tag != "tool-tip" or not self.tooltip:
            return
        match = re.match(r"(No|[\d,]+) contributions?\b", "".join(self.content).strip(), re.I)
        if match:
            value = match[1].replace(",", "")
            self.counts[self.tooltip] = int(value) if value.isdecimal() else 0
        self.tooltip = None

    def calendar(self):
        return {day: self.counts[key] for key, day in self.cells.items() if key in self.counts}


def date_range(start, end):
    return (start + timedelta(days=offset) for offset in range((end - start).days + 1))


def validate_calendar(days, start, end):
    dates = set(date_range(start, end))
    covered = {day: count for day, count in days.items() if day in dates}
    if covered.keys() != dates or any(type(n) is not int or n < 0 for n in covered.values()):
        raise ValueError("O GitHub retornou um calendário incompleto ou inválido.")
    return dict(sorted(covered.items()))


def graphql_calendar(user, start, end, token, verify_owner=False):
    owner = "viewer { login }" if verify_owner else ""
    query = f"""
    query($login: String!, $start: DateTime!, $end: DateTime!) {{
      {owner}
      user(login: $login) {{
        contributionsCollection(from: $start, to: $end) {{
          restrictedContributionsCount
          contributionCalendar {{
            weeks {{ contributionDays {{ date contributionCount }} }}
          }}
        }}
      }}
    }}
    """
    variables = {"login": user, "start": f"{start}T00:00:00Z", "end": f"{end}T23:59:59Z"}
    response = json.loads(get(API + "/graphql", token, {"query": query, "variables": variables}))
    data = response.get("data") or {}
    if response.get("errors") or not data.get("user"):
        raise ValueError("O GitHub não autorizou ou não retornou o calendário GraphQL.")
    if verify_owner and data["viewer"]["login"].casefold() != user.casefold():
        raise ValueError("PROFILE_METRICS_TOKEN pertence a outra conta.")
    collection = data["user"]["contributionsCollection"]
    days = {
        date.fromisoformat(cell["date"]): cell["contributionCount"]
        for week in collection["contributionCalendar"]["weeks"]
        for cell in week["contributionDays"]
    }
    return validate_calendar(days, start, end), collection["restrictedContributionsCount"]


@lru_cache(maxsize=8)
def public_year(user, year):
    # O endpoint público seleciona o ano de "to", mesmo em janelas entre anos.
    query = urlencode({"from": date(year, 1, 1), "to": date(year, 12, 31)})
    parser = PublicCalendar()
    parser.feed(get(f"https://github.com/users/{quote(user, safe='')}/contributions?{query}"))
    return {day: count for day, count in parser.calendar().items() if day.year == year}


def public_calendar(user, start, end):
    days = {}
    for year in range(start.year, end.year + 1):
        days.update(public_year(user, year))
    return validate_calendar(days, start, end)


def collect_calendar(user, start, end):
    private_token = os.environ.get("PROFILE_METRICS_TOKEN")
    if private_token:
        return graphql_calendar(user, start, end, private_token, verify_owner=True)

    # O calendário público é a referência dos números que o perfil já compartilha.
    public = public_calendar(user, start, end)
    repo_token = os.environ.get("GITHUB_TOKEN")
    if repo_token:
        try:
            graphql, restricted = graphql_calendar(user, start, end, repo_token)
        except HTTPError as error:
            if error.code not in (401, 403):
                raise
        except ValueError:
            pass
        else:
            if graphql == public:
                return graphql, restricted
    return public, None


def historical_total(user, first_day, recent):
    end = next(iter(recent)) - timedelta(days=1)
    total = sum(recent.values())
    while end >= first_day:
        start = max(first_day, date(end.year, 1, 1))
        window, _ = collect_calendar(user, start, end)
        total += sum(window.values())
        end = start - timedelta(days=1)
    return total


def public_repos(user):
    login = quote(user, safe="")
    token = os.environ.get("GITHUB_TOKEN")
    page = 1
    while True:
        repos = json.loads(get(f"{API}/users/{login}/repos?type=owner&per_page=100&page={page}", token))
        for repo in repos:
            if not repo["private"] and not repo["fork"] and repo["owner"]["login"].casefold() == user.casefold():
                yield repo
        if len(repos) < 100:
            return
        page += 1


def repository_stats(user):
    repos = list(public_repos(user))
    languages = Counter()
    login = quote(user, safe="")
    for repo in repos:
        slug = quote(repo["name"], safe="")
        # A linguagem do repositório do próprio perfil enviesaria a distribuição.
        if slug.casefold() == login.casefold():
            continue
        try:
            languages.update(json.loads(get(f"{API}/repos/{login}/{slug}/languages")))
        except HTTPError as error:
            if error.code != 404:
                raise
            # O repositório pode ter sido removido ou tornado privado durante a coleta.
            # Abortamos para que nenhuma coleta parcial seja publicada.
            raise ValueError("A lista de repositórios mudou durante a coleta. Tente novamente.") from None

    return {
        "repos": len(repos),
        "stars": sum(repo["stargazers_count"] for repo in repos),
        "forks": sum(repo["forks_count"] for repo in repos),
        "languages": languages,
    }


def collect(user, today):
    end = today
    start = end - timedelta(days=364)
    user_info = json.loads(get(f"{API}/users/{quote(user, safe='')}", os.environ.get("GITHUB_TOKEN")))
    first_day = date.fromisoformat(user_info["created_at"][:10])
    recent, restricted = collect_calendar(user, start, end)
    return recent, restricted, historical_total(user, first_day, recent), repository_stats(user)
