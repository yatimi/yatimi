"""Read-only public activity lookup. Requires an authenticated GitHub CLI."""
import datetime as dt
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ['UnveilKit', 'FinAI', 'ProtectedPasteboard']
KNOWN = PROJECTS + ['agent-guard', 'pnl', 'boosters-test-ios', 'MovaTestProject']


def normalize(user, start):
    contributions = user['contributionsCollection']
    if contributions['totalRepositoriesWithContributedCommits'] > 100 or user['repositories']['pageInfo']['hasNextPage']:
        raise RuntimeError('Incomplete project data')
    dates = {(start + dt.timedelta(days=i)).isoformat(): 0 for i in range(30)}
    for entry in contributions['commitContributionsByRepository']:
        repo = entry['repository']
        if not repo or repo['visibility'] != 'PUBLIC' or repo['nameWithOwner'] not in {'yatimi/' + n for n in KNOWN}:
            continue
        if entry['contributions']['pageInfo']['hasNextPage']:
            raise RuntimeError('Incomplete commit data')
        for node in entry['contributions']['nodes']:
            day = node['occurredAt'][:10]
            if day in dates:
                dates[day] += node['commitCount']
    projects = {p['name']:p for p in user['repositories']['nodes']}
    releases, tags = {}, {}
    for name in PROJECTS:
        project = projects[name]
        latest = project['latestRelease']
        if latest:
            if not latest['url'].startswith('https://github.com/yatimi/' + name + '/releases/tag/'):
                raise ValueError('Unexpected release URL')
            releases[name] = dict(tag=latest['tagName'], date=latest['publishedAt'][:10], url=latest['url'])
        for item in project['releases']['nodes']:
            if not item['isDraft'] and not item['isPrerelease'] and item['publishedAt']:
                day = item['publishedAt'][:10]
                if day in dates:
                    tags.setdefault(day, []).append(name+' '+item['tagName'])
    return {'days':dates,'release_days':tags,'latest':releases}


def collect():
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    start = now.date() - dt.timedelta(days=29)
    query = (ROOT / 'scripts/profile.graphql').read_text()
    raw = json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query,
        '-f','from='+start.isoformat()+'T00:00:00Z','-f','to='+now.strftime('%Y-%m-%dT%H:%M:%SZ')]))
    if raw.get('errors'):
        raise RuntimeError('Incomplete GitHub data')
    return normalize(raw['data']['user'], start)


if __name__ == '__main__':
    print(json.dumps(collect(), indent=2))
