#!/usr/bin/env python3
"""Journaled publication of staged planning files; recover after interruption."""
import argparse
import base64
from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile
from planning_validator import Workspace, check, safe_rel, sha

JOURNAL = '.planning/journal.json'
ROOT_FILES = {'PLANNING_CONFIG.json','OBJECTIVES.md','PLAN.md','ARCHITECTURE.md','PROGRESS.md','GLOSSARY.md'}


def atomic_write(path, data, temp_dir=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.planning-write-',dir=temp_dir or path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        sync_dir(path.parent)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def sync_dir(path):
    if os.name != 'nt':
        fd=os.open(path,os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)


@contextmanager
def lock(ws):
    p=ws.path('.planning/lock')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a+b') as f:
        if os.name=='nt':
            import msvcrt
            f.seek(0); f.write(b'0'); f.flush(); f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            try: yield
            finally: f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            try: yield
            finally: fcntl.flock(f.fileno(),fcntl.LOCK_UN)


def allowed(rel):
    return safe_rel(rel) and (rel in ROOT_FILES or (rel.startswith(('research/','decisions/')) and not rel.startswith('decisions/seed/') and Path(rel).suffix in {'.md','.json'} and all(not s.startswith('.') for s in rel.split('/'))))


def encode(data):
    return None if data is None else base64.b64encode(data).decode('ascii')


def decode(data):
    return None if data is None else base64.b64decode(data,validate=True)


def target_hash(data):
    return None if data is None else sha(data)


def journal_read(ws):
    path=ws.path(JOURNAL)
    if not path.exists(): return None
    j=json.loads(path.read_text(encoding='utf-8'))
    if j.get('schema_version')!=1 or not isinstance(j.get('entries'),list) or not j['entries']:
        raise ValueError('invalid recovery journal; preserve it for manual inspection')
    seen=set()
    for e in j['entries']:
        p=e['path']
        if not allowed(p) or p in seen: raise ValueError('unsafe/duplicate journal path')
        seen.add(p)
        for k in ('before','after'):
            if target_hash(decode(e[k]))!=e[k+'_hash']: raise ValueError('journal integrity mismatch')
        if e['after'] is None: raise ValueError('deletions not supported')
    return j


def clear(ws):
    p=ws.path(JOURNAL); p.unlink(); sync_dir(p.parent)


def rollback(ws, j):
    # Check every path first. Never overwrite an unrelated external change.
    for e in j['entries']:
        current=target_hash(ws.bytes(e['path']))
        if current not in (e['before_hash'],e['after_hash']):
            raise RuntimeError(f"recovery conflict: {e['path']}; journal preserved")
    for e in reversed(j['entries']):
        rel=e['path']; before=decode(e['before']); path=ws.path(rel)
        if before is None:
            if path.exists(): path.unlink(); sync_dir(path.parent)
            # Remove only empty attempt directories created by publication.
            p=path.parent
            while p!=ws.root and p.name.startswith('attempt-'):
                try: p.rmdir(); sync_dir(p.parent)
                except OSError: break
                p=p.parent
        elif target_hash(ws.bytes(rel))!=e['before_hash']: atomic_write(path,before,ws.path('.planning'))
    # Temporary files from interrupted atomic replace can leave empty attempt dirs.
    # Preserve other contents; validation exposes any unresolved conflict.
    errors,_,_=check(ws.root,allow_journal=True)
    if errors: raise RuntimeError('rollback restored prior bytes but validation failed: '+'; '.join(errors))
    clear(ws)
    return 'ROLLED_BACK'


def recover(root):
    ws=Workspace(root)
    with lock(ws):
        j=journal_read(ws)
        if j is None: return 'NO_JOURNAL'
        if all(target_hash(ws.bytes(e['path']))==e['after_hash'] for e in j['entries']):
            errors,_,_=check(ws.root,allow_journal=True)
            if not errors:
                clear(ws); return 'COMPLETED'
        return rollback(ws,j)


def publish(root, stage, fault=None):
    ws=Workspace(root); stage=Path(stage).resolve()
    if not stage.is_dir() or stage==ws.root or ws.root.is_relative_to(stage):
        raise ValueError('stage must be a separate directory containing changed files only')
    with lock(ws):
        if journal_read(ws) is not None: raise RuntimeError('unfinished journal; recover first')
        errors,_,_=check(ws.root)
        if errors: raise ValueError('current checkpoint invalid: '+'; '.join(errors))
        overlay={}
        for p in sorted(stage.rglob('*')):
            if p.is_symlink(): raise ValueError('symlink in stage')
            if p.is_file():
                rel=p.relative_to(stage).as_posix()
                if not allowed(rel): raise ValueError('disallowed staged path: '+rel)
                data=p.read_bytes(); data.decode('utf-8')
                if ws.bytes(rel)!=data: overlay[rel]=data
        if not overlay: return 'NO_CHANGES'
        # Accepted evidence is immutable: existing attempt/ADR artifacts may only be
        # supplemented; an in-progress report may be completed before approval.
        # Old manifests themselves may not be overwritten, even during re-review.
        for rel,data in overlay.items():
            attempt_parent=rel.rsplit('/',1)[0]
            closed_attempt=(rel.startswith('research/') and (ws.bytes(attempt_parent+'/gate.json') is not None or ws.bytes(attempt_parent+'/block.json') is not None))
            if ws.bytes(rel) is not None and (closed_attempt or rel.endswith(('/gate.json','/block.json')) or rel.startswith('decisions/ADR-')):
                raise ValueError('immutable evidence: '+rel)
        errors,_,_=check(ws.root,overlay=overlay,allow_journal=True)
        if errors: raise ValueError('candidate checkpoint invalid: '+'; '.join(errors))
        entries=[]
        for rel in sorted(overlay,key=lambda p:(p=='PROGRESS.md',p)):
            before=ws.bytes(rel); after=overlay[rel]
            entries.append({'path':rel,'before':encode(before),'after':encode(after),'before_hash':target_hash(before),'after_hash':target_hash(after)})
        j={'schema_version':1,'entries':entries}
        atomic_write(ws.path(JOURNAL),json.dumps(j,indent=2).encode())
        try:
            for i,e in enumerate(entries):
                if target_hash(ws.bytes(e['path']))!=e['before_hash']: raise RuntimeError('concurrent edit: '+e['path'])
                atomic_write(ws.path(e['path']),decode(e['after']),ws.path('.planning'))
                if fault: fault(i,e['path'])
            errors,_,_=check(ws.root,allow_journal=True)
            if errors: raise ValueError('published checkpoint failed validation: '+'; '.join(errors))
        except Exception:
            rollback(ws,j); raise
        clear(ws)
        return 'PUBLISHED'


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=Path.cwd())
    sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('publish'); a.add_argument('--stage',type=Path,required=True)
    sub.add_parser('recover'); a=p.parse_args()
    try: print(publish(a.root,a.stage) if a.command=='publish' else recover(a.root)); return 0
    except (ValueError,OSError,RuntimeError,KeyError,TypeError) as e: print('CHECKPOINT ERROR:',e); return 1

if __name__=='__main__': raise SystemExit(main())
