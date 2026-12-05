"""Read an explicitly supplied directory; no host configuration or record writes."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys

ADDRESS = re.compile(r'[^@\s,;]+@[^@\s,;]+')
KEYS = {'EMAIL', 'RELATED_EMAILS', 'IDENTITY_KEYS'}


def parse_record(text):
    people, addresses = [], set()
    for line in text.splitlines():
        key, sep, value = line.partition(':')
        if not sep:
            continue
        key, value = key.strip().upper(), value.strip()
        if key == 'PERSON':
            people.append(value)
        elif key in KEYS and value:
            for item in re.split(r'[,;]', value):
                item = item.strip()
                if key == 'IDENTITY_KEYS' and item.lower().startswith('exact email '):
                    item = item[len('exact email '):].strip()
                if not ADDRESS.fullmatch(item):
                    raise ValueError('Malformed address field')
                addresses.add(item.casefold())
    if len(people) != 1 or not people[0]:
        raise ValueError('Expected one nonempty PERSON field')
    return people[0], addresses


def lookup(directory, email):
    if not ADDRESS.fullmatch(email):
        raise ValueError('Expected one exact email address')
    # Do not silently drop no-follow protection on unsupported hosts.
    root = os.open(Path(directory), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    hits = []
    try:
        for name in sorted(os.listdir(root)):
            if not name.endswith('.md'):
                continue
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root)
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    raise ValueError('Directory records must be regular files')
                with os.fdopen(fd, 'r', encoding='utf-8', errors='strict', closefd=False) as stream:
                    person, addresses = parse_record(stream.read())
                if email.casefold() in addresses:
                    hits.append({'record': name, 'person': person})
            finally:
                os.close(fd)
    finally:
        os.close(root)
    return {'status': 'MISS' if not hits else 'HIT' if len(hits) == 1 else 'AMBIGUOUS',
            'matches': hits}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', required=True)
    parser.add_argument('--email', required=True)
    args = parser.parse_args(argv)
    try:
        result = lookup(args.directory, args.email)
    except (OSError, ValueError, UnicodeError, AttributeError):
        # Do not echo private record content, filesystem errors or addresses.
        print(json.dumps({'status': 'ERROR', 'matches': [],
                          'error': 'Invalid or unreadable directory, record or query'}))
        return 2
    print(json.dumps(result, ensure_ascii=True))
    return {'HIT': 0, 'MISS': 1, 'AMBIGUOUS': 3}[result['status']]


if __name__ == '__main__':
    sys.exit(main())
