#!/usr/bin/env python3
"""Create the public input tables from an authorized private reports.zip. Never copy raw inputs or logs.
Usage: set OPTI_PRIVATE_PATTERN locally to a regex matching confidential client identifiers, then run:
python scripts/sanitize_reports.py /private/reports.zip --root .
Review guide candidates for rights and sensitive data before publishing. Private industrial rows are not exported.
"""
import argparse, csv, io, json, zipfile, hashlib, collections, pathlib, re, os

def write(path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        w=csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('archive',type=pathlib.Path); p.add_argument('--root',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]); a=p.parse_args()
    private_pattern=os.environ.get('OPTI_PRIVATE_PATTERN')
    if not private_pattern:
        p.error('Set OPTI_PRIVATE_PATTERN locally to match confidential client names and identifiers.')
    private_filter=re.compile(private_pattern, re.I)
    out=a.root/'data'; out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.archive) as z:
        def read(name):
            hits=[n for n in z.namelist() if pathlib.PurePosixPath(n).name==name]; assert len(hits)==1
            return list(csv.DictReader(io.StringIO(z.read(hits[0]).decode('utf-8-sig'))))
        runs,metrics,refs,logs,overall=[read(n) for n in ('runs.csv','metrics_long.csv','reference.csv','logs.csv','overall.csv')]
    fields='id model task rep status model_returned elapsed api_seconds input_tokens output_tokens cached_tokens cache_write_tokens reasoning_tokens cost_usd cost_known fetch_count pages_visited finish_reason score'.split()
    clean=[{k:r[k] for k in fields} for r in runs]; write(out/'runs.csv',clean)
    mf='run_id model task rep metric value'.split(); write(out/'metrics_long.csv',[{k:r[k] for k in mf} for r in metrics]); write(out/'reported_overall.csv',overall)
    # Compare both independently exported representations of run metrics.
    lookup={(r['run_id'],r['metric']):float(r['value']) for r in metrics}
    for r in runs:
        for k,v in json.loads(r['metrics']).items(): assert abs(float(v)-lookup[(r['id'],k)])<1e-8
    summaries=[]
    for t,k in sorted({(x['task'],x['kind']) for x in refs}):
        g=[x for x in refs if (x['task'],x['kind'])==(t,k)]; yes={x['canonical_key'] for x in g if x['verdict']=='accept'}; no={x['canonical_key'] for x in g if x['verdict']=='reject'}
        summaries.append(dict(task=t,kind=k,candidate_rows=len(g),accepted_canonical_keys=len(yes),rejected_canonical_keys=len(no),mixed_verdict_keys=len(yes&no),manual_rows=sum(int(x['manual_entry']) for x in g)))
    write(out/'reference_summary.csv',summaries)
    grades=collections.Counter(int(x['grade']) for x in refs if x['task']=='T2'); write(out/'search_grade_counts.csv',[{'grade':i,'pairs':grades[i]} for i in range(4)])
    dims=collections.Counter(); seen=set()
    for x in refs:
        if x['task']=='T1' and x['verdict']=='accept' and x['canonical_key'] not in seen:
            seen.add(x['canonical_key']); dims[json.loads(x['payload'])['dim_code']]+=1
    write(out/'dimension_type_counts.csv',[dict(dim_code=k,accepted_associations=v) for k,v in sorted(dims.items(),key=lambda x:(-x[1],x[0]))])
    # Only public-guide candidate variants. Re-key private database IDs; retain grouping and review flags.
    # No association with individual runs is available in this export.
    keymap={}; records=[]
    for x in refs:
        if x['task'] not in ('T3','T4a','T4b'):continue
        scope=(x['task'],x['kind'],x['canonical_key']); keymap.setdefault(scope,f'G{len(keymap)+1:05d}')
        payload=json.loads(x['payload']); text=json.dumps(payload,ensure_ascii=False)
        if private_filter.search(text) or re.search(r'AIza[\w-]{25,}|sk-[\w-]{20,}|BEGIN .*PRIVATE KEY|[\w.%+-]+@[\w.-]+\.[a-zA-Z]{2,}',text,re.I): raise ValueError('Guide candidate requires privacy review; candidate file not written')
        records.append(dict(candidate_id=f'C{len(records)+1:05d}',task=x['task'],kind=x['kind'],canonical_group=keymap[scope],verdict=x['verdict'],numeric_ok=int(x['numeric_ok']),evidence_ok=int(x['evidence_ok']),type_ok=int(x['type_ok']),manual_entry=int(x['manual_entry']),payload=payload))
    with (out/'guide_reference_candidates.jsonl').open('w',encoding='utf-8') as f:
        for x in records:f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
    events=[]
    for x in logs:
        m=x['message']; kind=None; dropped=0
        if 'Revalidated saved' in m:
            kind='revalidate_option_b' if 'Option B' in m else 'revalidate_date_unit_fix'; match=re.search(r'(\d+) claim\(s\) dropped',m); dropped=int(match.group(1)) if match else 0
        elif 'Explicit technical retry' in m:kind='technical_retry'
        elif 'continue-lot:' in m:kind='resume_missing_lot'
        if kind:events.append(dict(run_id=x['run_id'],date=x['created_at'][:10],event=kind,claims_dropped=dropped))
    write(out/'interventions.csv',events)
    (out/'private_report_sha256.txt').write_text(hashlib.sha256(a.archive.read_bytes()).hexdigest()+'  reports.zip\n')
    print(f'Exported {len(clean)} runs, {len(metrics)} metrics, {len(records)} guide candidate variants and {len(events)} interventions.')
if __name__=='__main__':main()
