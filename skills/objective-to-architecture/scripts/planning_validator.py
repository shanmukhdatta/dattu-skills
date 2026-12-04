#!/usr/bin/env python3
"""Portable, read-only planning evidence validation (not a semantic or agent audit)."""
import argparse
import hashlib
import json
import re
from pathlib import Path

CORE_GATES = {'requirements', 'coherence', 'acceptance_tests', 'resource_fit', 'research_license'}
STATUSES = {'PENDING', 'PENDING_REVIEW', 'IN_PROGRESS', 'APPROVED', 'BLOCKED', 'NEEDS_REVIEW'}
OVERALL = {'NOT_STARTED', 'IN_PROGRESS', 'DESIGN_INCOMPLETE', 'DESIGN_COMPLETE_WITH_BLOCKERS', 'DESIGN_READY_FOR_USER_REVIEW'}
CONFIG = 'PLANNING_CONFIG.json'
PREFLIGHT = 'research/PREFLIGHT.md'
REGISTRY = 'OBJECTIVES.md'
LEDGER = 'PROGRESS.md'
CANONICAL = ('PLAN.md', 'ARCHITECTURE.md')
FINAL = 'research/FINAL_REVIEW.md'
FINAL_GATE = 'research/final-gate.json'
ID = re.compile(r'OBJ-\d{2,}')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_rel(path):
    return (isinstance(path, str) and bool(path) and '\\' not in path and
            not path.startswith('/') and all(p not in ('', '.', '..') for p in path.split('/')) and
            not re.match(r'^[A-Za-z]:', path))


def positive(v):
    return type(v) is int and v > 0


def nonempty(v):
    return isinstance(v, str) and bool(v.strip())


def unique_strings(v):
    return isinstance(v, list) and all(nonempty(x) for x in v) and len(set(v)) == len(v)


class Workspace:
    """Overlay enables candidate validation before changing live files."""
    def __init__(self, root, overlay=None):
        self.root = Path(root).resolve()
        self.overlay = overlay or {}

    def path(self, rel):
        if not safe_rel(rel):
            raise ValueError(f'unsafe path: {rel!r}')
        p = self.root / rel
        if not p.resolve().is_relative_to(self.root):
            raise ValueError(f'outside workspace: {rel}')
        for parent in [p, *p.parents]:
            if parent == self.root:
                break
            if parent.is_symlink():
                raise ValueError(f'symlink not permitted: {rel}')
        return p

    def bytes(self, rel):
        p = self.path(rel)
        if rel in self.overlay:
            return self.overlay[rel]
        return p.read_bytes() if p.is_file() else None

    def text(self, rel):
        data = self.bytes(rel)
        return data.decode('utf-8') if data is not None else None

    def names(self, rel):
        p = self.path(rel)
        names = {x.name for x in p.iterdir()} if p.is_dir() else set()
        names |= {k[len(rel)+1:].split('/')[0] for k in self.overlay if k.startswith(rel + '/')}
        return names


def rows(body, regex):
    return [[s.strip() for s in l.strip().strip('|').split('|')]
            for l in body.splitlines() if re.match(regex, l)]


def sections(body):
    """Top-level H2 headings outside fenced code; retain actual section bytes except separator newlines."""
    result = {}
    current = None
    buf = []
    fence = None
    def emit():
        if current is not None:
            result.setdefault(current, []).append((''.join(buf).rstrip('\r\n') + '\n').encode('utf-8'))
    for line in body.splitlines(keepends=True):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line.rstrip('\r\n'))
        if marker:
            m = marker[1]
            if fence is None:
                fence = m
            elif m[0] == fence[0] and len(m) >= len(fence) and not marker[2].strip():
                fence = None
        if fence is None and line.startswith('## '):
            emit()
            match = re.match(r'^## (OBJ-\d{2,}) — .+', line)
            current = match[1] if match else None
            buf = []
        if current is not None:
            buf.append(line)
    emit()
    return result


def read_field(text, name):
    values = re.findall(r'^' + re.escape(name) + r':\s*([^\r\n]+)$', text, re.M)
    return values[0].strip() if len(values) == 1 else None


def config_from(ws):
    c = json.loads(ws.text(CONFIG) or '{}')
    if not isinstance(c, dict) or c.get('schema_version') != 2:
        raise ValueError('missing/unsupported planning config schema_version 2')
    for key in ('project',):
        if not nonempty(c.get(key)):
            raise ValueError(f'config {key} missing')
    for key in ('review_inputs', 'requirement_ids', 'domain_gates'):
        if not unique_strings(c.get(key)):
            raise ValueError(f'config {key} must contain unique nonempty strings')
    if not c['review_inputs'] or not all(safe_rel(p) for p in c['review_inputs']):
        raise ValueError('config review_inputs must include project idea/requirements')
    if any(p in (CONFIG, REGISTRY, LEDGER, *CANONICAL, PREFLIGHT, FINAL, FINAL_GATE) or p.startswith(('research/', 'decisions/')) for p in c['review_inputs']):
        raise ValueError('review_inputs must be stable project input paths, not generated planning outputs')
    if any(not re.fullmatch(r'[a-z][a-z0-9_]*', g) or g in CORE_GATES for g in c['domain_gates']):
        raise ValueError('domain_gates must be unique non-core snake_case names')
    return c


def check(root, overlay=None, allow_journal=False):
    ws = Workspace(root, overlay)
    errors = []
    def err(message):
        errors.append(message)
    def read(path):
        try:
            s = ws.text(path)
            if s is None:
                err(f'missing file: {path}')
                return ''
            return s
        except (OSError, ValueError, UnicodeError) as e:
            err(f'unreadable {path}: {e}')
            return ''
    def load(path):
        try:
            v = json.loads(read(path))
            if not isinstance(v, dict):
                raise ValueError('expected object')
            return v
        except (ValueError, TypeError) as e:
            err(f'invalid manifest {path}: {e}')
            return {}
    def verify_files(m, required, label):
        files = m.get('files')
        if not isinstance(files, dict):
            err(f'{label}: files map missing')
            return {}
        if not required <= files.keys():
            err(f'{label}: missing evidence entries {sorted(required - files.keys())}')
        for p, digest in files.items():
            try:
                data = ws.bytes(p)
                if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest) or data is None or sha(data) != digest:
                    err(f'{label}: stale/missing hash {p}')
            except (OSError, ValueError) as e:
                err(f'{label}: unsafe/unreadable evidence {p}: {e}')
        return files
    if not allow_journal and (ws.root / '.planning/journal.json').exists():
        err('unfinished checkpoint journal: run planning_checkpoint.py recover')
    try:
        config = config_from(ws)
    except (ValueError, OSError, TypeError) as e:
        return errors + [f'config: {e}'], 0, 0
    core_inputs = {CONFIG, REGISTRY, PREFLIGHT, *config['review_inputs']}
    gates = CORE_GATES | set(config['domain_gates'])
    for path in config['review_inputs']:
        if not read(path).strip():
            err(f'empty project input: {path}')
    registry = rows(read(REGISTRY), r'^\|\s*OBJ-\d{2,}\s*\|')
    ids = [r[0] for r in registry]
    if not ids or len(ids) != len(set(ids)):
        err('objective registry must have nonempty unique objective IDs')
    progress = read(LEDGER)
    ledger = {}
    for r in rows(progress, r'^\|\s*OBJ-\d{2,}\s*\|'):
        if len(r) != 7:
            err(f'bad ledger row: {r}'); continue
        oid, status, attempt, rev, adr, gate, reason = r
        if oid in ledger:
            err(f'duplicate ledger row: {oid}')
        if status not in STATUSES or not re.fullmatch(r'[0-9]+', attempt) or not (rev == '—' or re.fullmatch(r'[1-9][0-9]*', rev)):
            err(f'{oid}: invalid status or counters'); continue
        ledger[oid] = (status, int(attempt), None if rev == '—' else int(rev), adr, gate, reason)
    if list(ledger) != ids:
        err('ledger IDs/order must exactly match registry')
    canonical = {p: sections(read(p)) for p in CANONICAL}
    approved = {oid: r[2] for oid, r in ledger.items() if r[0] == 'APPROVED'}
    blocked = {}
    deps = {}
    author_refs = set()
    review_refs = set()
    manifests = set()
    for p, doc in canonical.items():
        for oid in doc:
            if oid not in approved:
                err(f'{p}: accepted heading without approval: {oid}')
    for oid, (status, attempt, rev, adr, gate, reason) in ledger.items():
        prefix = f'research/{oid}/attempt-{attempt:03d}/'
        try:
            names = ws.names(f'research/{oid}')
        except (ValueError, OSError) as e:
            err(f'{oid}: attempt path error {e}'); names = set()
        expected_names = {f'attempt-{i:03d}' for i in range(1, attempt+1)} if attempt <= 10000 else set()
        found_names = {n for n in names if n.startswith('attempt-')}
        if found_names != expected_names or attempt > 10000:
            err(f'{oid}: attempt counter/directory mismatch')
        for name in expected_names & found_names:
            if not read(f'research/{oid}/{name}/requirements.md').strip():
                err(f'{oid}: attempt {name} lacks requirements')
        if status in {'PENDING', 'PENDING_REVIEW'} and attempt != 0:
            err(f'{oid}: pending initial status has attempts')
        if status in {'IN_PROGRESS', 'NEEDS_REVIEW', 'BLOCKED', 'APPROVED'} and attempt < 1:
            err(f'{oid}: {status} requires a reserved attempt')
        if status != 'APPROVED':
            if rev is not None or adr != '—' or (status != 'BLOCKED' and gate != '—'):
                err(f'{oid}: non-approved row has active approval fields')
            if status == 'BLOCKED':
                if not reason or not re.search(r'owner:\s*\S', reason) or not re.search(r'next:\s*\S', reason):
                    err(f'{oid}: blocked reason needs owner and next action')
                if gate != prefix+'block.json':
                    err(f'{oid}: blocked manifest path mismatch')
                m = load(gate)
                if (m.get('schema_version') != 2 or m.get('objective') != oid or m.get('attempt') != attempt or m.get('verdict') != 'BLOCK' or
                    not all(nonempty(m.get(k)) for k in ('reason', 'owner', 'next_action'))):
                    err(f'{oid}: invalid blocker manifest')
                for key in ('reason','owner','next_action'):
                    if nonempty(m.get(key)) and m[key] not in reason:
                        err(f'{oid}: blocker manifest conflicts with ledger {key}')
                verify_files(m, {prefix+'requirements.md', prefix+'blocker.md'}, oid+' blocker')
                if not read(prefix+'blocker.md').strip(): err(f'{oid}: empty blocker evidence')
                blocked[oid] = gate
                manifests.add(gate)
            continue
        if not positive(rev) or adr != f'decisions/ADR-{oid}-r{rev}.md' or gate != prefix+'gate.json':
            err(f'{oid}: invalid active revision/manifest paths')
        m = load(gate)
        manifests.add(gate)
        if (m.get('schema_version') != 2 or m.get('objective') != oid or m.get('revision') != rev or m.get('attempt') != attempt or m.get('verdict') != 'PASS'):
            err(f'{oid}: manifest identity/revision/verdict mismatch')
        if m.get('gates') != dict.fromkeys(gates, 'PASS'):
            err(f'{oid}: configured gates must all PASS')
        required = core_inputs | {adr, *(prefix+n for n in ('requirements.md','synthesis.md','architecture-delta.md','review.md'))}
        files = verify_files(m, required, oid)
        research = sorted(p for p in files if re.fullmatch(re.escape(prefix)+r'research-0[1-3]\.md', p))
        try:
            actual_research = sorted(prefix+n for n in ws.names(prefix.rstrip('/')) if re.fullmatch(r'research-0[1-3]\.md', n))
        except (ValueError,OSError):
            actual_research = []
        if not research or research != actual_research:
            err(f'{oid}: missing or unbound research reports')
        authors = []
        for path in [prefix+'synthesis.md', prefix+'architecture-delta.md', *research]:
            a = read_field(read(path), 'Author ref')
            if not nonempty(a):
                err(f'{oid}: missing author ref in {path}')
            else:
                authors.append(a)
        reviewer = m.get('independent_reviewer')
        review = read(prefix+'review.md')
        if not nonempty(reviewer) or reviewer in authors or read_field(review,'Reviewer ref') != reviewer or read_field(review,'Verdict') != 'PASS':
            err(f'{oid}: review verdict or reviewer conflicts with authors/manifest')
        if len(authors) != len(set(authors)) or not unique_strings(m.get('authors')) or set(m['authors']) != set(authors):
            err(f'{oid}: author references missing, duplicate or conflicting')
        try:
            if set(json.loads(read_field(review,'Author refs') or 'null')) != set(authors):
                err(f'{oid}: review author refs mismatch')
        except (TypeError, ValueError):
            err(f'{oid}: invalid review author refs')
        author_refs.update(authors)
        if nonempty(reviewer): review_refs.add(reviewer)
        # Review records must bind the exact proposal and section digests, not merely claim PASS.
        for field,path in [('Synthesis SHA-256',prefix+'synthesis.md'),('Delta SHA-256',prefix+'architecture-delta.md')]:
            if not nonempty(files.get(path)) or read_field(review,field) != files.get(path):
                err(f'{oid}: review {field} mismatch')
        section_hashes = m.get('sections')
        if not isinstance(section_hashes,dict) or set(section_hashes)!=set(CANONICAL):
            err(f'{oid}: section hash map missing')
            section_hashes = {}
        for path, label in [('PLAN.md','Plan section SHA-256'),('ARCHITECTURE.md','Architecture section SHA-256')]:
            chunks = canonical[path].get(oid,[])
            if len(chunks)!=1 or sha(chunks[0]) != section_hashes.get(path) or read_field(review,label)!=section_hashes.get(path):
                err(f'{oid}: stale/missing reviewed section in {path}')
        if not unique_strings(m.get('preflight_facts')) or not m['preflight_facts'] or not read(PREFLIGHT).strip():
            err(f'{oid}: missing preflight evidence')
        try:
            if json.loads(read_field(review,'Gate verdicts') or 'null') != dict.fromkeys(gates,'PASS'):
                err(f'{oid}: review gate verdicts mismatch')
        except ValueError:
            err(f'{oid}: invalid review gate verdicts')
        try:
            if json.loads(read_field(review,'Evidence hashes') or 'null') != {p:h for p,h in files.items() if p != prefix+'review.md'}:
                err(f'{oid}: review evidence hash map mismatch')
        except ValueError:
            err(f'{oid}: invalid review evidence hash map')
        if read_field(review,'ADR SHA-256') != files.get(adr) or not nonempty(files.get(adr)):
            err(f'{oid}: review ADR hash mismatch')
        if read_field(review,'Preflight SHA-256') != files.get(PREFLIGHT) or not nonempty(files.get(PREFLIGHT)):
            err(f'{oid}: review preflight hash mismatch')
        d = m.get('dependencies')
        if not isinstance(d,dict):
            err(f'{oid}: dependency map missing'); continue
        deps[oid]=d
        try:
            if json.loads(read_field(review,'Dependency revisions') or 'null') != d:
                err(f'{oid}: review dependency map mismatch')
        except ValueError:
            err(f'{oid}: invalid review dependency map')
        for other, revision in d.items():
            if other == oid or not positive(revision) or approved.get(other) != revision:
                err(f'{oid}: stale/unapproved dependency {other}')
    visiting, done = set(), set()
    def visit(oid):
        if oid in visiting:
            err(f'approved dependency cycle at {oid}'); return
        if oid in done: return
        visiting.add(oid)
        for other in deps.get(oid,{}): visit(other)
        visiting.remove(oid); done.add(oid)
    for oid in deps: visit(oid)
    overall = re.findall(r'^Overall:\s*`(\w+)`', progress,re.M)
    global_blockers = [r[0] for r in rows(progress,r'^\|\s*BLOCK-\d+\s*\|') if len(r)<3 or r[2].lower() not in {'informational','resolved','not applicable'}]
    if len(set(global_blockers)) != len(global_blockers): err('duplicate unresolved global blocker IDs')
    if len(overall)!=1 or overall[0] not in OVERALL:
        err('invalid overall status')
    elif overall[0]=='NOT_STARTED' and any(r[0] not in {'PENDING','PENDING_REVIEW'} or r[1] for r in ledger.values()):
        err('NOT_STARTED contradicts ledger')
    elif overall[0] in {'DESIGN_READY_FOR_USER_REVIEW','DESIGN_COMPLETE_WITH_BLOCKERS'}:
        ready = overall[0]=='DESIGN_READY_FOR_USER_REVIEW'
        if ready and (set(approved)!=set(ids) or global_blockers):
            err('READY requires all objectives approved and no unresolved global blockers')
        if not ready and (set(approved)|set(blocked)!=set(ids) or not (blocked or global_blockers)):
            err('COMPLETE_WITH_BLOCKERS requires terminal objectives and actual blockers')
        m=load(FINAL_GATE)
        verdict='PASS' if ready else 'BLOCK'
        reviewer=m.get('independent_reviewer')
        review=read(FINAL)
        if (m.get('schema_version')!=2 or m.get('verdict')!=verdict or m.get('revisions')!=approved or m.get('blocked')!=blocked or m.get('global_blockers')!=global_blockers or
            not nonempty(reviewer) or reviewer in author_refs|review_refs or read_field(review,'Reviewer ref')!=reviewer or read_field(review,'Verdict')!=verdict):
            err('final review missing, stale or inconsistent')
        coverage=m.get('coverage')
        if not isinstance(coverage,dict) or set(coverage)!=set(config['requirement_ids']) or any(not isinstance(v,str) or v not in ({'COVERED'} if ready else {'COVERED','BLOCKED','GAP'}) for v in coverage.values()):
            err('final requirement coverage map invalid')
        required=core_inputs|{*CANONICAL,LEDGER,FINAL,*manifests}
        if ws.bytes('GLOSSARY.md') is not None: required.add('GLOSSARY.md')
        files=verify_files(m,required,'final review')
        for field, expected in [('Revision map',approved),('Blocked map',blocked),('Global blockers',global_blockers),('Coverage map',coverage),('Evidence hashes',{p:h for p,h in files.items() if p!=FINAL})]:
            try:
                if json.loads(read_field(review,field) or 'null')!=expected: err(f'final review {field} mismatch')
            except ValueError: err(f'final review invalid {field}')
    return errors,len(approved),len(ledger)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.cwd())
    args=p.parse_args()
    try:
        errors,approved,total=check(args.root)
    except (OSError,ValueError,TypeError,RecursionError) as e:
        errors,approved,total=[str(e)],0,0
    for error in errors: print('ERROR:',error)
    print(f"PLANNING STRUCTURE: {'FAIL' if errors else 'PASS'} ({approved}/{total} approved; not semantic verification)")
    return bool(errors)

if __name__=='__main__':
    raise SystemExit(main())
