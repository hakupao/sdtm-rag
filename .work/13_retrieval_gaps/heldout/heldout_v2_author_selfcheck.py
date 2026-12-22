import json,subprocess,re,collections,os
K='/Volumes/DevSSD/Project/sdtm-rag/vendor/sdtm-pedia/knowledge_base/'
q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'heldout_v2_author.json')))
print(len(q),collections.Counter((x['class'],x['lang']) for x in q),len({x['id'] for x in q}))
bad=0
for x in q:
    s=x['answer_quote']; g=subprocess.run(['grep','-cF','--',s,K+x['answer_file']],capture_output=True,text=True).stdout.strip()
    h=subprocess.run(['grep','-cxF','--',x['answer_heading'],K+x['answer_file']],capture_output=True,text=True).stdout.strip()
    tw=[t.replace(K,'') for t in subprocess.run(['grep','-rlF','--',s,K],capture_output=True,text=True).stdout.split('\n') if t and not t.endswith(x['answer_file'])]
    ok=g!='0' and h=='1' and 40<=len(s)<=200 and '|' not in s and '\n' not in s
    if x['class'] in 'AB': ok&=bool(re.search(r'--[A-Z]{2,}',x['question']))
    if x['class']=='C':
        ok&=not re.search(r'core|role|type|req|exp|perm|num|char',x['question'],re.I)
        cur=None; v=[]
        for l in open(K+x['answer_file']):
            if l.startswith('### '): cur=l[4:].strip()
            elif l.strip()==f"- **{x['attr']}:** {x['value']}": v.append(cur)
        ok&=v==x['expect_vars']; print(x['id'],x['domain'],x['attr'],x['value'],len(v),v)
    bad+=not ok; print('OK ' if ok else 'BAD',x['id'],len(s),x['answer_file'],'|',x['answer_heading'],'|',s,'| twins',tw)
print('bad',bad)
