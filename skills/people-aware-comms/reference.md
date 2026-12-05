# Identity and communication stance

## Exact lookup outcomes

- HIT: one exact directory record; verify its provenance, freshness and agreed
  stance before use. A record is not proof its subject controls an account.
- MISS: not in this projection; do not infer the person does not exist. Check
  export lag through the host's approved source route when relevant.
- AMBIGUOUS: multiple records match; keep them separate and ask for resolution.
  Do not silently deduplicate aliases or choose the most familiar name.
- ERROR: missing, unsafe or unreadable input is not a MISS or an all-clear.

For new/stale actors, establish exact identity, organisation/role, prior contact,
open offers and evidence relevant to this ask. Use bounded authorised sources;
mailbox access, public search and record updates remain separate permissions.
Prefer headers/snippets and reviewed summaries; no broad mailbox crawl or raw
message filing. Preserve mailbox/source provenance and compartment boundaries.
Public role pages and correspondence are evidence, not authority to act.

## Stance and short asks

Confirm materially uncertain relationship depth, formality, open offers or CCs
with the user. Reuse an existing current agreed stance; do not turn every draft
into a questionnaire. Select the few questions that unblock the next decision.
Cold contact needs who/why; introduced follow-up can acknowledge the actual
prior contact; ongoing partners need a direct ask; trusted colleagues often
need a short question plus separate evidence. Never fabricate prior contact.

Record only authorised facts and links. Keep proposed and agreed stance distinct,
mark review dates and explicit unknowns. Separate people and organisations;
link only evidenced relationships. Do not infer identity or trust from a shared
surname, name similarity, CC frequency or a semantic search result. Closing or
changing an open offer requires actual evidence and record-writing authority.

## Offline helper

Python 3.11+, standard library only. Example with a synthetic directory:

```text
python3 scripts/exact_directory.py --directory ./synthetic-directory --email person@example.com
```

Each immediate UTF-8 `.md` record has one `PERSON:` line and optional `EMAIL:`,
`RELATED_EMAILS:` or `IDENTITY_KEYS:` fields with comma/semicolon-separated exact
addresses. Keys may repeat for additional addresses, but PERSON must be unique
and nonempty. The helper treats email case-insensitively as the existing donor
does; it does not establish mailbox-provider canonicalisation or alias equality.
Names are labels, never identity keys. It reads no other rooms and rejects
symlinks for the final directory and immediate record entries. Ancestor path
components are host-selected, not sandboxed. Linux is the declared helper
platform; other platforms are unqualified. No implicit home path, recursion,
network, logging or record mutation.
Keep results in private custody: even path/name output can contain personal data.

JSON status and matching record filenames/person labels are returned. Exit codes:
HIT 0, MISS 1, ERROR 2, AMBIGUOUS 3. The whole directory must parse successfully;
a bad record must not become a false unique match. Duplicate records remain
ambiguous even if their person labels are identical. A successful read does not
prove the source remained unchanged after inspection or authorise its use.
