#!/usr/bin/env python3
"""Initialize a project's missing planning workspace without inventing objectives or overwriting files."""
import argparse
import json
from pathlib import Path
from planning_validator import Workspace, rows, CONFIG, REGISTRY, LEDGER, check, config_from


def initialize(root, project, inputs=None, domain_gates=None, requirement_ids=None):
    ws=Workspace(root); created=[]
    def create(rel,text):
        p=ws.path(rel); p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            with p.open('x',encoding='utf-8') as f: f.write(text)
            created.append(rel)
    available=[p for p in ('IDEA.md','idea.md','PROBLEM_STATEMENT.md','CONSTRAINTS.md') if ws.path(p).is_file()]
    if not ws.path(CONFIG).exists():
        inputs=inputs or available
        if not inputs or any(not (ws.text(p) or '').strip() for p in inputs):
            raise ValueError('provide nonempty project idea/requirements inputs first')
    if not ws.path(REGISTRY).is_file():
        raise ValueError('derive/confirm OBJECTIVES.md from project inputs before initialization; no objectives invented')
    ids=[r[0] for r in rows(ws.text(REGISTRY),r'^\|\s*OBJ-\d{2,}\s*\|')]
    if not ids or len(ids)!=len(set(ids)): raise ValueError('registry needs unique objective rows')
    if not ws.path(CONFIG).exists():
        create(CONFIG,json.dumps({'schema_version':2,'project':project,'review_inputs':inputs,'requirement_ids':requirement_ids or [],'domain_gates':domain_gates or []},indent=2)+'\n')
    config_from(ws)
    create('PLAN.md','# Implementation plan\n\n## Approved designs\n\n')
    create('ARCHITECTURE.md','# System architecture\n\n## Scored or operational boundary\n\n')
    create('GLOSSARY.md','# Domain glossary\n\n')
    create(LEDGER,'# Planning checkpoint\n\nOverall: `NOT_STARTED`\n\n| ID | Status | Attempts | Revision | ADR | Gate | Reason / next action |\n|---|---|---:|---:|---|---|---|\n'+''.join(f'| {oid} | PENDING | 0 | — | — | — | — |\n' for oid in ids))
    for d in ('research','decisions','issues'): ws.path(d).mkdir(exist_ok=True)
    errors,_,_=check(root)
    if errors: raise ValueError('workspace requires reconciliation: '+'; '.join(errors))
    return created


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--project',required=True);p.add_argument('--input',action='append');p.add_argument('--domain-gate',action='append');p.add_argument('--requirement',action='append');a=p.parse_args()
    try: print('Initialized:',', '.join(initialize(a.root,a.project,a.input,a.domain_gate,a.requirement)) or 'existing workspace unchanged'); return 0
    except (ValueError,OSError,TypeError) as e: print('INITIALIZATION ERROR:',e);return 1

if __name__=='__main__': raise SystemExit(main())
