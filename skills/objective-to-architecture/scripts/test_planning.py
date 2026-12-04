"""Synthetic tests: these fixtures are never real project approvals."""
import json
import tempfile
import unittest
from pathlib import Path
from planning_validator import check, sha, sections, CORE_GATES
from init_planning import initialize
from planning_checkpoint import publish, recover

class Crash(BaseException): pass

class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'project'; self.root.mkdir()
        self.put('IDEA.md','A local document organizer.\n')
        self.ids=['OBJ-01','OBJ-07','OBJ-103']
        self.put('OBJECTIVES.md','\n'.join(f'| {i} | Synthetic objective |' for i in self.ids)+'\n')
        initialize(self.root,'Document organizer', ['IDEA.md'], ['privacy'], ['NEED-A','NEED-B'])
        self.put('research/PREFLIGHT.md','Synthetic verified facts\n')
    def put(self,p,s):
        f=self.root/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(s,encoding='utf-8')
    def get(self,p): return (self.root/p).read_text(encoding='utf-8')
    def digest(self,p): return sha((self.root/p).read_bytes())
    def setrow(self,oid,status,a=0,rev='—',adr='—',gate='—',reason='—'):
        s=self.get('PROGRESS.md'); lines=s.splitlines(); lines=[f'| {oid} | {status} | {a} | {rev} | {adr} | {gate} | {reason} |' if l.startswith(f'| {oid} |') else l for l in lines]; self.put('PROGRESS.md','\n'.join(lines)+'\n')
    def overall(self,s):
        import re
        self.put('PROGRESS.md',re.sub(r'^Overall: `\w+`',f'Overall: `{s}`',self.get('PROGRESS.md'),flags=re.M))
    def approve(self,oid,deps=None):
        deps=deps or {}; self.overall('IN_PROGRESS'); pre=f'research/{oid}/attempt-001/'; adr=f'decisions/ADR-{oid}-r1.md'; authors=[f'{oid}-orch',f'{oid}-arch',f'{oid}-research']; reviewer=f'{oid}-review'
        for p,content in [('requirements.md','Synthetic requirements\n'),('synthesis.md',f'Author ref: {authors[0]}\n'),('architecture-delta.md',f'Author ref: {authors[1]}\n'),('research-01.md',f'Author ref: {authors[2]}\n')]: self.put(pre+p,content)
        self.put(adr,'Synthetic ADR\n')
        for p in ['PLAN.md','ARCHITECTURE.md']: self.put(p,self.get(p)+f'\n## {oid} — Synthetic\n\nExpected behavior.\n')
        sh={p:sha(sections(self.get(p))[oid][0]) for p in ('PLAN.md','ARCHITECTURE.md')}
        paths=['PLANNING_CONFIG.json','OBJECTIVES.md','IDEA.md','research/PREFLIGHT.md',adr]+[pre+n for n in ('requirements.md','synthesis.md','architecture-delta.md','research-01.md')]
        self.put(pre+'review.md',f'Reviewer ref: {reviewer}\nAuthor refs: {json.dumps(authors)}\nVerdict: PASS\nSynthesis SHA-256: {self.digest(pre+"synthesis.md")}\nDelta SHA-256: {self.digest(pre+"architecture-delta.md")}\nPlan section SHA-256: {sh["PLAN.md"]}\nArchitecture section SHA-256: {sh["ARCHITECTURE.md"]}\nPreflight SHA-256: {self.digest("research/PREFLIGHT.md")}\nDependency revisions: {json.dumps(deps)}\nGate verdicts: {json.dumps(dict.fromkeys(CORE_GATES|{"privacy"},"PASS"))}\nADR SHA-256: {self.digest(adr)}\nEvidence hashes: {json.dumps({p:self.digest(p) for p in paths})}\n')
        paths=['PLANNING_CONFIG.json','OBJECTIVES.md','IDEA.md','research/PREFLIGHT.md',adr]+[pre+n for n in ('requirements.md','synthesis.md','architecture-delta.md','research-01.md','review.md')]
        m={'schema_version':2,'objective':oid,'revision':1,'attempt':1,'verdict':'PASS','independent_reviewer':reviewer,'authors':authors,'gates':dict.fromkeys(CORE_GATES|{"privacy"},"PASS"),'files':{p:self.digest(p) for p in paths},'sections':sh,'dependencies':deps,'preflight_facts':['PF-1']}
        self.put(pre+'gate.json',json.dumps(m)); self.setrow(oid,'APPROVED',1,1,adr,pre+'gate.json'); return pre
    def block(self,oid):
        self.overall('IN_PROGRESS'); pre=f'research/{oid}/attempt-001/'; self.put(pre+'requirements.md','Synthetic requirements\n'); self.put(pre+'blocker.md','Evidence of missing capability\n'); m={'schema_version':2,'objective':oid,'attempt':1,'verdict':'BLOCK','reason':'missing capability','owner':'User','next_action':'decide','files':{pre+n:self.digest(pre+n) for n in ('requirements.md','blocker.md')}}; self.put(pre+'block.json',json.dumps(m)); self.setrow(oid,'BLOCKED',1,gate=pre+'block.json',reason='missing capability; owner: User; next: decide'); return pre
    def mutate(self,path,fn): self.put(path,fn(self.get(path)))
    def manifest_edit(self,p,fn): m=json.loads(self.get(p)); fn(m); self.put(p,json.dumps(m))
    def errors(self): return check(self.root)[0]
    def assertPass(self): self.assertEqual(self.errors(),[])
    def assertFail(self,word): self.assertTrue(any(word in e for e in self.errors()),self.errors())
    def final(self,blocked=False):
        revisions={}; blocks={}; paths=['PLANNING_CONFIG.json','OBJECTIVES.md','IDEA.md','research/PREFLIGHT.md','PLAN.md','ARCHITECTURE.md','PROGRESS.md','GLOSSARY.md','research/FINAL_REVIEW.md']
        for oid in self.ids:
            if blocked and oid==self.ids[-1]: pre=self.block(oid); blocks[oid]=pre+'block.json'; paths.append(pre+'block.json')
            else: pre=self.approve(oid); revisions[oid]=1; paths.append(pre+'gate.json')
        self.overall('DESIGN_COMPLETE_WITH_BLOCKERS' if blocked else 'DESIGN_READY_FOR_USER_REVIEW'); verdict='BLOCK' if blocked else 'PASS'; coverage={'NEED-A':'COVERED','NEED-B':'BLOCKED' if blocked else 'COVERED'}
        fields={'Revision map':revisions,'Blocked map':blocks,'Global blockers':[],'Coverage map':coverage,'Evidence hashes':{p:self.digest(p) for p in paths if p!='research/FINAL_REVIEW.md'}}
        self.put('research/FINAL_REVIEW.md',f'Reviewer ref: fresh-final\nVerdict: {verdict}\n'+''.join(f'{k}: {json.dumps(v)}\n' for k,v in fields.items())); self.put('research/final-gate.json',json.dumps({'schema_version':2,'verdict':verdict,'independent_reviewer':'fresh-final','revisions':revisions,'blocked':blocks,'global_blockers':[],'coverage':coverage,'files':{p:self.digest(p) for p in paths}}))
    def stage(self,files):
        st=Path(self.tmp.name)/'stage'; st.mkdir(exist_ok=True)
        for p,s in files.items(): f=st/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(s,encoding='utf-8')
        return st
    def test_universal_three_noncontiguous_ids(self): self.assertPass()
    def test_other_sizes_no_domain_gate(self):
        for count in (1, 27):
            r=Path(self.tmp.name)/f'project-{count}'; r.mkdir(); (r/'IDEA.md').write_text('A different project')
            (r/'OBJECTIVES.md').write_text('\n'.join(f'| OBJ-{i:02d} | Objective |' for i in range(1,count+1)))
            initialize(r,'Different project'); self.assertEqual(check(r),([],0,count))
    def test_reinitialize_preserves(self): self.assertEqual(initialize(self.root,'ignored'),[]); self.assertPass()
    def test_duplicate_registry(self): self.put('OBJECTIVES.md',self.get('OBJECTIVES.md')+'| OBJ-01 | dup |\n'); self.assertFail('unique objective')
    def test_duplicate_ledger(self): self.put('PROGRESS.md',self.get('PROGRESS.md')+'| OBJ-01 | PENDING | 0 | — | — | — | — |\n'); self.assertFail('duplicate ledger')
    def test_unsubstantiated_approval(self): self.setrow('OBJ-01','APPROVED',1); self.assertFail('manifest')
    def test_valid_approval_and_dependency(self): self.approve('OBJ-01');self.approve('OBJ-07',{'OBJ-01':1});self.assertPass()
    def test_stale_research(self): pre=self.approve('OBJ-01'); self.put(pre+'research-01.md','changed');self.assertFail('stale/missing hash')
    def test_stale_preflight(self): self.approve('OBJ-01');self.put('research/PREFLIGHT.md','changed');self.assertFail('stale/missing hash research/PREFLIGHT.md')
    def test_stale_project_input(self): self.approve('OBJ-01');self.put('IDEA.md','changed');self.assertFail('stale/missing hash IDEA.md')
    def test_modified_plan_section(self): self.approve('OBJ-01');self.mutate('PLAN.md',lambda s:s.replace('Expected behavior.','Changed.'));self.assertFail('section in PLAN.md')
    def test_modified_architecture_section(self): self.approve('OBJ-01');self.mutate('ARCHITECTURE.md',lambda s:s.replace('Expected behavior.','Changed.'));self.assertFail('section in ARCHITECTURE.md')
    def test_append_other_section_preserves_hash(self): self.approve('OBJ-01');self.approve('OBJ-07');self.assertPass()
    def test_stale_dependency(self): self.approve('OBJ-01');self.approve('OBJ-07',{'OBJ-01':2});self.assertFail('stale/unapproved dependency')
    def test_dependency_cycle(self): self.approve('OBJ-01',{'OBJ-07':1});self.approve('OBJ-07',{'OBJ-01':1});self.assertFail('dependency cycle')
    def test_block_without_attempt(self): self.overall('IN_PROGRESS');self.setrow('OBJ-01','BLOCKED',reason='missing; owner: User; next: decide');self.assertFail('reserved attempt')
    def test_block_without_evidence(self): pre=self.block('OBJ-01');(self.root/(pre+'blocker.md')).unlink();self.assertFail('stale/missing hash')
    def test_valid_block(self): self.block('OBJ-01');self.assertPass()
    def test_attempt_count_mismatch(self): self.overall('IN_PROGRESS');self.setrow('OBJ-01','IN_PROGRESS',2);self.assertFail('counter/directory')
    def test_review_verdict_even_rehashed(self): pre=self.approve('OBJ-01');self.mutate(pre+'review.md',lambda s:s.replace('Verdict: PASS','Verdict: BLOCK'));self.manifest_edit(pre+'gate.json',lambda m:m['files'].update({pre+'review.md':self.digest(pre+'review.md')}));self.assertFail('review verdict')
    def test_same_reviewer_as_author(self): pre=self.approve('OBJ-01');self.mutate(pre+'review.md',lambda s:s.replace('Reviewer ref: OBJ-01-review','Reviewer ref: OBJ-01-orch'));self.manifest_edit(pre+'gate.json',lambda m:m.update(independent_reviewer='OBJ-01-orch'));self.manifest_edit(pre+'gate.json',lambda m:m['files'].update({pre+'review.md':self.digest(pre+'review.md')}));self.assertFail('review verdict')
    def test_review_gate_contradiction(self):
        pre=self.approve('OBJ-01'); self.mutate(pre+'review.md',lambda s:s.replace('"privacy": "PASS"','"privacy": "FAIL"')); self.manifest_edit(pre+'gate.json',lambda m:m['files'].update({pre+'review.md':self.digest(pre+'review.md')})); self.assertFail('review gate verdicts')
    def test_missing_domain_gate(self): pre=self.approve('OBJ-01');self.manifest_edit(pre+'gate.json',lambda m:m['gates'].pop('privacy'));self.assertFail('configured gates')
    def test_premature_ready(self): self.overall('DESIGN_READY_FOR_USER_REVIEW');self.assertFail('READY requires')
    def test_premature_section(self): self.put('PLAN.md','## OBJ-01 — Premature\n');self.assertFail('without approval')
    def test_blocked_final_requires_review(self): self.final(True);(self.root/'research/FINAL_REVIEW.md').unlink();self.assertFail('final review')
    def test_valid_blocked_final(self): self.final(True);self.assertPass()
    def test_valid_ready(self): self.final();self.assertPass()
    def test_stale_final_ledger(self): self.final();self.put('PROGRESS.md',self.get('PROGRESS.md')+'\nChanged.\n');self.assertFail('stale/missing hash PROGRESS.md')
    def test_invalid_stage_no_live_edit(self): st=self.stage({'PLAN.md':'## OBJ-01 — Premature\n'}); before=self.get('PLAN.md');self.assertRaises(ValueError,publish,self.root,st);self.assertEqual(self.get('PLAN.md'),before);self.assertPass()
    def test_publish_real_candidate_fixture(self):
        import shutil
        base=Path(self.tmp.name)/'base'; shutil.copytree(self.root,base)
        self.approve('OBJ-01'); changed={}
        for p in self.root.rglob('*'):
            if p.is_file():
                rel=p.relative_to(self.root).as_posix(); old=base/rel
                if not old.exists() or p.read_bytes()!=old.read_bytes(): changed[rel]=p.read_text()
        st=self.stage(changed); self.assertEqual(publish(base,st),'PUBLISHED'); self.assertEqual(check(base),([],1,3))
    def test_process_exit_recovery(self):
        import subprocess,sys
        old=self.get('PLAN.md'); st=self.stage({'PLAN.md':old+'New\n','PROGRESS.md':self.get('PROGRESS.md')+'New\n'})
        code='import os,sys; from planning_checkpoint import publish; publish(sys.argv[1],sys.argv[2],lambda *_:os._exit(71))'
        proc=subprocess.run([sys.executable,'-c',code,str(self.root),str(st)],cwd=Path(__file__).resolve().parent)
        self.assertEqual(proc.returncode,71); self.assertEqual(recover(self.root),'ROLLED_BACK');self.assertEqual(self.get('PLAN.md'),old);self.assertPass()
    def test_publish_and_resume(self): st=self.stage({'PLAN.md':self.get('PLAN.md')+'New note\n','GLOSSARY.md':self.get('GLOSSARY.md')+'Term\n'});self.assertEqual(publish(self.root,st),'PUBLISHED');self.assertEqual(recover(self.root),'NO_JOURNAL');self.assertPass()
    def test_crash_rollback(self): old=self.get('PLAN.md');st=self.stage({'PLAN.md':old+'New\n','PROGRESS.md':self.get('PROGRESS.md')+'New\n'});self.assertRaises(Crash,publish,self.root,st,lambda *_:(_ for _ in ()).throw(Crash()));self.assertFail('unfinished checkpoint');self.assertEqual(recover(self.root),'ROLLED_BACK');self.assertEqual(self.get('PLAN.md'),old);self.assertPass()
    def test_crash_after_last_write_finishes(self): st=self.stage({'PLAN.md':self.get('PLAN.md')+'New\n'});self.assertRaises(Crash,publish,self.root,st,lambda *_:(_ for _ in ()).throw(Crash()));self.assertEqual(recover(self.root),'COMPLETED');self.assertPass()
    def test_concurrent_edit_preserved(self): st=self.stage({'PLAN.md':self.get('PLAN.md')+'New\n','PROGRESS.md':self.get('PROGRESS.md')+'New\n'});self.assertRaises(Crash,publish,self.root,st,lambda *_:(_ for _ in ()).throw(Crash()));self.put('PLAN.md','External edit\n');self.assertRaises(RuntimeError,recover,self.root);self.assertEqual(self.get('PLAN.md'),'External edit\n');self.assertTrue((self.root/'.planning/journal.json').exists())
    def test_crash_new_attempt_rolls_back(self): old=self.get('PROGRESS.md');new=old.replace('`NOT_STARTED`','`IN_PROGRESS`').replace('OBJ-01 | PENDING | 0','OBJ-01 | IN_PROGRESS | 1');st=self.stage({'PROGRESS.md':new,'research/OBJ-01/attempt-001/requirements.md':'New requirements\n'});self.assertRaises(Crash,publish,self.root,st,lambda *_:(_ for _ in ()).throw(Crash()));self.assertEqual(recover(self.root),'ROLLED_BACK');self.assertPass()
    def test_stage_rejects_historical_attempt_edit(self):
        pre=self.approve('OBJ-01');st=self.stage({pre+'review.md':'Changed historical review'});self.assertRaisesRegex(ValueError,'immutable evidence',publish,self.root,st)
    def test_stage_rejects_seed_edit(self): st=self.stage({'decisions/seed/old.md':'no'});self.assertRaises(ValueError,publish,self.root,st)
    def test_fenced_headings_ignored(self): self.put('PLAN.md','```md\n## OBJ-01 — example\n```\n');self.assertPass()

if __name__=='__main__': unittest.main()
