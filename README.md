# Audience-aware communication

Four independently loadable skills: audience-aware-communication,
journalistic-editing, people-aware-comms and communication-review. The first
merges purpose/ask guidance; the last is a generic communication quality check,
not an organisation-specific reputation policy.

An optional Python exact-directory lookup is included with people-aware-comms.
It requires an explicit directory, makes no network calls and writes no records.
No personal writing corpus, contact list, credentials, service or upstream
writing skill is bundled. See [migration boundary](MIGRATION.md).

Load only the relevant skill entrypoint under skills/.
Optional host voice, disclosure and communication authority rules remain host
owned. This skill does not authorize sending or publishing.

Run packaging tests: `python3 -I -m unittest discover -s tests -v` (Python 3.11+).
GPL-3.0-only. Source availability is not proof of installation or runtime
adoption. Assisted-by: Briar.
