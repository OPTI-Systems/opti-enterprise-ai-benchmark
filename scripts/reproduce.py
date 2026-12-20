#!/usr/bin/env python3
"""Verify recorded run metrics and regenerate all aggregate tables from public inputs only.
This reproduces arithmetic, not original model outputs, judgments or execution.
"""
import csv, json, statistics as st, pathlib, collections, math, argparse, hashlib, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
MODELS=['neon','astra','opus','sonnet']; TASKS=['T1','T2','T3','T4a','T4b']
WEIGHTS={'T1':.25,'T2':.25,'T3':.125,'T4a':.125,'T4b':.25}
def read(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def close(a,b):assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-8),(a,b)
def score(task,m):
    if task=='T1':
        # Exported evidence = accepted supported keys / reference keys. Composite uses predicted-key denominator.
        e=m['evidence']*(m['tp']+m['fn'])/(m['tp']+m['fp']) if m['tp']+m['fp'] else 1
        return 100*(.7*m['f1']+.2*m['numeric_f1']+.05*e+.05)
    if task=='T2':return 100*(.8*m['ndcg']+.1*m['top1']+.1*m['hard_ok'])
    if task=='T3':return 100*(.75*m['f1']+.1*m['classification']+.1*m['evidence']+.05*m['coverage'])
    if task=='T4a':return 100*(.8*m['f1']+.1*m['classification']+.1*m['evidence'])
    return 100*(.8*m['f1']+.05*m['node_f1']+.05*m['classification']+.1*m['evidence'])
def main(root=ROOT):
    data=root/'data'; out=root/'results'; runs=read(data/'runs.csv'); long=read(data/'metrics_long.csv'); reported={x['model']:x for x in read(data/'reported_overall.csv')}
    assert len(runs)==60 and len(long)==525
    assert {(r['model'],r['task'],int(r['rep'])) for r in runs}=={(m,t,i) for m in MODELS for t in TASKS for i in [1,2,3]}
    lookup={r['id']:r for r in runs}; mm=collections.defaultdict(dict)
    for r in long:
        rr=lookup[r['run_id']]; assert all(rr[k]==r[k] for k in ['model','task','rep']); assert r['metric'] not in mm[r['run_id']]; mm[r['run_id']][r['metric']]=float(r['value'])
    for r in runs:
        m=mm[r['id']]; close(float(r['score']),m['score'])
        if r['status']=='complete':
            close(score(r['task'],m),m['score'])
            if 'tp' in m:
                tp,fp,fn=[m[k] for k in ('tp','fp','fn')]; close(m['precision'],tp/(tp+fp)); close(m['recall'],tp/(tp+fn)); close(m['f1'],2*tp/(2*tp+fp+fn))
        else:assert m=={'score':0.0}
    refs=read(data/'reference_summary.csv'); variants=[json.loads(line) for line in (data/'guide_reference_candidates.jsonl').read_text(encoding='utf-8').splitlines() if line]
    for r in refs:
        if r['task'] not in ('T3','T4a','T4b'):continue
        g=[v for v in variants if v['task']==r['task'] and v['kind']==r['kind']]; yes={v['canonical_group'] for v in g if v['verdict']=='accept'}; no={v['canonical_group'] for v in g if v['verdict']=='reject'}
        assert (len(g),len(yes),len(no),len(yes&no))==tuple(int(r[k]) for k in ('candidate_rows','accepted_canonical_keys','rejected_canonical_keys','mixed_verdict_keys'))
    summary=[]; metrics=[]; totals=[]; costs=[]; failures=[]
    for model in MODELS:
        g=[r for r in runs if r['model']==model]; per={}
        for task in TASKS:
            h=[r for r in g if r['task']==task]; ok=[r for r in h if r['status']=='complete']; s=[float(r['score']) for r in h]; cost=sum(float(r['cost_usd']) for r in h); known=all(r['cost_known']=='1' for r in h); per[task]=st.mean(s)
            summary.append(dict(model=model,task=task,planned_runs=3,valid_final=len(ok),mean_score_all=per[task],mean_score_valid_only=st.mean(float(r['score']) for r in ok) if ok else '',min_score=min(s),max_score=max(s),sample_sd=st.stdev(s),reported_cost_usd=cost,cost_complete=int(known),median_elapsed_seconds=st.median(float(r['elapsed']) for r in h)))
            for k in sorted(set().union(*(mm[r['id']].keys() for r in ok))):
                values=[mm[r['id']][k] for r in ok if k in mm[r['id']]];metrics.append(dict(model=model,task=task,metric=k,n=len(values),mean=st.mean(values),min=min(values),max=max(values),sample_sd=st.stdev(values) if len(values)>1 else ''))
            k={'T1':'exact_products','T2':'successes','T3':'tp','T4a':'tp','T4b':'tp'}[task]; unit={'T1':'100 exact products','T2':'1 query meeting recorded success rule','T3':'100 accepted claims','T4a':'100 accepted claims','T4b':'100 accepted edges'}[task]; n=sum(mm[r['id']][k] for r in ok); scale=1 if task=='T2' else 100
            costs.append(dict(model=model,task=task,unit=unit,correct_units=n,reported_cost_usd=cost,cost_complete=int(known),cost_per_unit_usd=scale*cost/n if n and known else ''))
        total=sum(float(r['cost_usd']) for r in g); weighted=sum(per[t]*WEIGHTS[t] for t in TASKS);close(weighted,float(reported[model]['overall']));close(total,float(reported[model]['cost_usd']))
        totals.append(dict(model=model,weighted_score_all=weighted,valid_final=sum(r['status']=='complete' for r in g),planned_runs=15,reported_cost_usd=total,cost_complete=int(all(r['cost_known']=='1' for r in g)),elapsed_minutes_sum=sum(float(r['elapsed']) for r in g)/60,final_failure_cost_usd=sum(float(r['cost_usd']) for r in g if r['status']!='complete')))
    for r in runs:
        if r['status']!='complete':failures.append({k:r[k] for k in ['id','model','task','rep','status','finish_reason','cost_usd']})
    for name,rows in [('model_summary',totals),('task_summary',summary),('metrics_valid_only',metrics),('cost_metrics',costs),('failed_runs',failures)]:write(out/(name+'.csv'),rows)
    # Post-hoc robustness checks. Original results remain unchanged.
    sensitivity=[]; variability=[]
    for model in MODELS:
        means={t:next(x['mean_score_all'] for x in summary if x['model']==model and x['task']==t) for t in TASKS}
        alt=[]
        for r in runs:
            if r['model']==model and r['task']=='T2':
                m=mm[r['id']]
                alt.append(100*(.8*m['ndcg']+.1*m['top1'])/.9 if r['status']=='complete' else 0)
        original=sum(means[t]*WEIGHTS[t] for t in TASKS)
        sensitivity.append(dict(model=model,original_weighted_score=original,equal_task_weights=st.mean(means.values()),weighted_without_T2_hard_ok=original+WEIGHTS['T2']*(st.mean(alt)-means['T2']),alternative_T2_mean=st.mean(alt)))
        for t in TASKS:
            h=sorted((r for r in runs if r['model']==model and r['task']==t),key=lambda r:int(r['rep']))
            v=[float(r['score']) for r in h]
            variability.append(dict(model=model,task=t,n_planned=len(v),n_usable=sum(r['status']=='complete' for r in h),rep1=v[0],rep2=v[1],rep3=v[2],mean=st.mean(v),minimum=min(v),maximum=max(v),range=max(v)-min(v),sample_sd=st.stdev(v)))
    write(out/'sensitivity.csv',sensitivity); write(out/'run_variability.csv',variability)
    order=lambda k: sorted(MODELS,key=lambda model:next(r[k] for r in sensitivity if r['model']==model),reverse=True)
    assert order('original_weighted_score')==order('equal_task_weights')==order('weighted_without_T2_hard_ok')
    # One row per accepted canonical group; keep every accepted variant and its review flags.
    # This is not a new annotation or exhaustive gold standard. Rejected variants remain in JSONL.
    ref_dir=root/'datasets'/'guide-1'/'references'
    for t,k,name,expected in [('T3','claim','guide_quantitative_web_reference',227),('T4a','claim','guide_quantitative_document_reference',187),('T4b','edge','guide_cross_reference_edges',144)]:
        groups=collections.defaultdict(list)
        for v in variants:
            if v['task']==t and v['kind']==k and v['verdict']=='accept':groups[v['canonical_group']].append(v)
        rows=[]
        for group,values in sorted(groups.items()):
            rows.append(dict(canonical_group=group,task=t,kind=k,accepted_variant_count=len(values),accepted_candidate_ids_json=json.dumps([v['candidate_id'] for v in values],ensure_ascii=False,separators=(',',':')),accepted_variants_json=json.dumps(values,ensure_ascii=False,separators=(',',':'))))
        assert len(rows)==expected
        assert sum(r['accepted_variant_count'] for r in rows)==sum(v['task']==t and v['kind']==k and v['verdict']=='accept' for v in variants)
        write(ref_dir/(name+'.csv'),rows)
    guide=root/'datasets'/'guide-1'; manifest=json.loads((guide/'manifest.json').read_text(encoding='utf-8'))
    digest=lambda b:hashlib.sha256(b).hexdigest()
    text=(guide/manifest['guide_text_file']).read_bytes()
    assert digest(text)==manifest['guide_text_sha256']
    # Physical page markers in the archived representation.
    page_ids=[int(n) for n in re.findall(r'(?m)^\s*=== PAGINA (\d+) ===\s*$',text.decode('utf-8'))]
    assert page_ids==list(range(1,173)), page_ids[:10]
    assert len(manifest['web_pages'])==6
    for p in manifest['web_pages']:
        b=(guide/p['file']).read_bytes(); v=json.loads(b)
        assert digest(b)==p['file_sha256'] and digest(v['content_markdown'].encode('utf-8'))==p['content_sha256']
        assert v['url']==p['url'] and not v['truncated']
    print('PASS: sensitivity ordering; 20 task/model variability rows; 558 accepted canonical guide groups; all source snapshot hashes and 172 page markers.')
    print('PASS: 60 run identities; 525 metric records; per-run scores and P/R/F1; four reported overall scores and costs; public guide reference counts.')
    print(f'Final usable outputs: {sum(x["valid_final"] for x in totals)}/60; recorded cost: ${sum(x["reported_cost_usd"] for x in totals):.6f} (incomplete).')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=pathlib.Path,default=ROOT);main(p.parse_args().root)
