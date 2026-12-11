"""Generate a native PBIP using the same PBIR / model.bim structure as Module 4.
Native rendering and DAX refresh must be checked in Power BI Desktop on Windows.
"""
from pathlib import Path, PureWindowsPath
import json,uuid,copy,math,sys
import pipeline
ROOT=Path(__file__).resolve().parent
NAME='FIN360_Module5_FPA'
def build(root=ROOT,target=None,windows_root=None):
    root=Path(root);target=Path(target or root/'powerbi/native_project');templates=root/'powerbi/templates';tables=pipeline.calculate(root)
    def load(n):return json.loads((templates/n).read_text(encoding='utf-8'))
    def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    def uid(key):return uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m5/'+key).hex[:20]
    def tag(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m5/'+key))
    def fmt(k):
        return '0.00%' if k.endswith('_margin') or k in {'variance_pct','crop_mix','contribution_ratio','margin_of_safety'} else '#,##0.00;(#,##0.00);-'
    model=load('model.json');model['name']=NAME;model['model']['tables']=[];byname={}
    for name,rows in tables.items():
        keys=list(rows[0]);cols=[];mtypes=[];quoted=[];numeric=[]
        for k in keys:
            values=[r[k] for r in rows if r[k] is not None];numeric_col=all(isinstance(v,(int,float)) for v in values)
            dtype='double' if numeric_col else 'string';typ='type number' if numeric_col else 'type text'
            if k in {'month','decision_date'} and not numeric_col:dtype='dateTime';typ='type date'
            cc=dict(name=k,dataType=dtype,sourceColumn=k,summarizeBy='none',lineageTag=tag(name+'/'+k))
            if dtype=='double':cc['formatString']=fmt(k)
            if dtype=='dateTime':cc['formatString']='yyyy-MM-dd'
            cols.append(cc);mtypes.append('{"'+k+'", '+typ+'}');quoted.append('"'+k+'"');
            if dtype!='string':numeric.append('"'+k+'"')
        path=str(PureWindowsPath(windows_root)/'output'/(name+'.csv')) if windows_root else str((root/'output'/(name+'.csv')).resolve())
        path=path.replace('"','""')
        expr=['let',f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {'+', '.join(numeric)+'}),','    Typed = Table.TransformColumnTypes(Nulls, {'+', '.join(mtypes)+'}, "en-US"),','    Selected = Table.SelectColumns(Typed, {'+', '.join(quoted)+'})','in','    Selected']
        td=dict(name=name,lineageTag=tag(name),columns=cols,measures=[],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]);model['model']['tables'].append(td);byname[name]=td
    def measure(t,n,e,fs):
        n='M5 '+n
        if n not in [m['name'] for m in byname[t]['measures']]:byname[t]['measures'].append(dict(name=n,expression=e,formatString=fs,lineageTag=tag(t+'/'+n)))
        return (t,n,'Measure')
    model['model']['annotations'][0]['value']=json.dumps(list(tables))
    def metric(k,title,fs='#,##0.00'):
        return measure('summary',title,f'CALCULATE(MAX(\'summary\'[value]), \'summary\'[metric] = "{k}")',fs)
    def m(t,k,title=None):return measure(t,title or k.replace('_',' ').title(),f'SELECTEDVALUE(\'{t}\'[{k}])',fmt(k))
    def field(t,k):return (t,k,'Column')
    def project(q):
        t,k,kind=q;return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
    rep=target/(NAME+'.Report');sem=target/(NAME+'.SemanticModel');pages=rep/'definition/pages';order=[];vis_count=0
    def page(num,title,cards,graphs,tab):
        nonlocal vis_count
        pid=uid('page'+str(num));order.append(pid);d=load('page.json');d.update(name=pid,displayName=f'{num:02} | {title}');write(pages/pid/'page.json',d)
        def add(kind,title,state,x,y,w,h,sort=None):
            nonlocal vis_count
            vis_count+=1;vid=uid('visual'+str(vis_count));v=load(kind+'.json');v['name']=vid;v['position']=dict(x=x,y=y,z=vis_count*1000,width=w,height=h,tabOrder=vis_count*1000);query={'queryState':{role:{'projections':[project(q) for q in fields]} for role,fields in state.items()}}
            if sort:query['sortDefinition']={'sort':[{'field':project(sort)['field'],'direction':'Ascending'}]}
            v['visual']['query']=query;v['visual']['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']="'"+title.replace("'","''")+"'";write(pages/pid/'visuals'/vid/'visual.json',v)
        for i,(title,q) in enumerate(cards):
            w=1240/len(cards);add('card',title,{'Values':[q]},20+i*w,12,w-8,100)
        top=125 if cards else 12
        for i,(kind,title,category,ys) in enumerate(graphs):
            w=1240/len(graphs);add(kind,title,{'Category':[category],'Y':ys},20+i*w,top,w-12,325,category)
        start=top+340 if graphs else top
        for i,(title,t,keys) in enumerate(tab):
            w=1240/len(tab);add('tableEx',title,{'Values':[field(t,k) for k in keys]},20+i*w,start,w-12,700-start)
    chk=measure('validation','Checks',"COUNTROWS('validation')",'0');passed=measure('validation','Passed checks','CALCULATE(COUNTROWS(\'validation\'), \'validation\'[status] = "PASS")','0');failed=measure('validation','Failed checks','[M5 Checks] - [M5 Passed checks]','0')
    page(1,'Executive overview | historical',[('FY26 revenue | INR cr',metric('fy26_revenue','FY26 revenue')),('FY26 PAT | INR cr',metric('fy26_pat','FY26 PAT')),('FY26 revenue growth',metric('fy26_growth','FY26 growth','0.00%'))],[],[('Reported consolidated P&L | INR cr | FY and H1 are separate periods','history',['period','revenue','operating_ebitda','pbt','pat','ebitda_margin'])])
    page(2,'FY27 original illustrative budget',[('Original FY27 revenue budget | INR cr',metric('fy27_budget_revenue','FY27 budget revenue'))],[('clusteredColumnChart','Budget by half year | INR cr',field('budget','period'),[m('budget','revenue','Budget revenue'),m('budget','variable_proxy','Budget variable proxy'),m('budget','fixed_proxy','Budget fixed proxy')])],[('Original FY27 plan | INR cr','budget',['period','revenue','operating_ebitda','pbt','pat','ebitda_margin'])])
    page(3,'H1 actual vs budget',[('Favorable revenue variance | INR cr',metric('h1_revenue_variance','H1 revenue variance')),('Favorable EBITDA variance | INR cr',metric('h1_ebitda_variance','H1 EBITDA variance'))],[('clusteredBarChart','Favorable-positive variance | INR cr',field('variance','metric'),[m('variance','favorable_cr','Favorable variance')]),('clusteredBarChart','EBITDA bridge | INR cr',field('bridge','driver'),[m('bridge','impact_cr','Bridge impact')])],[('Actual versus illustrative budget | INR cr','variance',['metric','budget_cr','actual_cr','favorable_cr','variance_pct'])])
    page(4,'Rolling forecast and scenarios',[('FY27 base revenue | INR cr',metric('fy27_base_revenue','FY27 base revenue')),('Next 12m base revenue | INR cr',metric('next12_base_revenue','Next 12m base revenue'))],[('clusteredColumnChart','FY27 revenue outlook | INR cr',field('outlook','scenario'),[m('outlook','fy27_revenue','FY27 outlook revenue')]),('clusteredColumnChart','FY27 EBITDA and PAT outlook | INR cr',field('outlook','scenario'),[m('outlook','fy27_ebitda','FY27 outlook EBITDA'),m('outlook','fy27_pat','FY27 outlook PAT')])],[('Illustrative FY27 and next 12 months','outlook',['scenario','fy27_revenue','fy27_ebitda','fy27_pat','next12_revenue','next12_ebitda'])])
    page(5,'Segment profitability',[],[('clusteredColumnChart','Reported segment results | INR cr',field('segments','period'),[m('segments','nutrient_result','Nutrient segment result'),m('segments','crop_result','Crop segment result')]),('clusteredColumnChart','Segment result / gross segment revenue',field('segments','period'),[m('segments','nutrient_margin','Nutrient margin'),m('segments','crop_margin','Crop margin')])],[('FY and H1 periods | compare like with like','segments',['period','nutrient','crop_protection','nutrient_margin','crop_margin','segment_revenue_difference'])])
    page(6,'Working capital and cash release',[('Illustrative cash release | INR cr',metric('wc_cash_release','WC cash release'))],[('clusteredColumnChart','Year-end proxy days',field('working_capital','period'),[m('working_capital','inventory_days','Inventory days'),m('working_capital','trade_receivable_days','Trade receivable days'),m('working_capital','subsidy_days_proxy','Subsidy days proxy')]),('clusteredBarChart','Cash release sensitivity | INR cr',field('wc_actions','driver'),[m('wc_actions','cash_release_cr','Action cash release')])],[('Cash and working capital | INR cr','working_capital',['period','current_ratio','operating_wc','cfo','capex','cash_after_capex'])])
    page(7,'Management accounting | synthetic case',[('Contribution | INR',m('cvp','contribution_inr','Total contribution')),('Break-even sales | INR',m('cvp','break_even_sales_inr','Break-even sales')),('Margin of safety',m('cvp','margin_of_safety','Margin of safety'))],[('clusteredColumnChart','Budget vs actual contribution | INR',field('unit_economics','product'),[m('unit_economics','budget_cm_inr','Budget contribution'),m('unit_economics','actual_cm_inr','Actual contribution')])],[('Price-volume-cost bridge | INR','unit_economics',['product','volume_effect_inr','price_effect_inr','cost_effect_inr','contribution_per_unit','contribution_per_hour'])])
    page(8,'Cost initiatives and capital appraisal',[('Best feasible annual savings | INR cr',metric('selected_savings','Selected savings')),('Illustrative capex NPV | INR cr',metric('capex_npv','Investment NPV')),('FY27 capex budget | INR cr',metric('capex_budget','Capex budget'))],[('clusteredColumnChart','Illustrative project cash flow | INR cr',field('capex','year'),[m('capex','cashflow_cr','Cash flow'),m('capex','pv_cr','Discounted cash flow')])],[('Feasible initiative combinations | INR cr','initiatives',['selection','cost_cr','saving_cr'])])
    page(9,'Assumptions, controls and provenance',[('Pipeline checks',chk),('Passed',passed),('Failed',failed)],[],[('Model assumptions | illustrative','assumptions',['parameter','value','classification']),('Control results','validation',['check_name','status','detail'])])
    page(10,'Source register and historical data',[],[],[('Primary filing source register','sources',['source_id','description','url','scope'])])
    d=load('project.json');d['artifacts'][0]['report']['path']=NAME+'.Report';write(target/(NAME+'.pbip'),d)
    d=load('definition.pbir');d['datasetReference']['byPath']['path']='../'+NAME+'.SemanticModel';write(rep/'definition.pbir',d)
    write(rep/'definition/report.json',load('report.json'));write(rep/'definition/version.json',load('version.json'));d=load('pages.json');d.update(pageOrder=order,activePageName=order[0]);write(pages/'pages.json',d);write(sem/'definition.pbism',load('definition.pbism'));write(sem/'model.bim',model)
    # Case-insensitive namespace test: protect against the Module 4 column/measure collision.
    colnames={c['name'].casefold() for t in byname.values() for c in t['columns']}
    measures=[m['name'].casefold() for t in byname.values() for m in t['measures']]
    assert len(measures)==len(set(measures)), 'Duplicate measure names'
    assert not colnames.intersection(measures), 'Column/measure collision'
    # field and position structural verification
    for path in pages.glob('*/visuals/*/visual.json'):
        v=json.loads(path.read_text());pos=v['position'];assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
        for role in v['visual']['query']['queryState'].values():
            for pr in role['projections']:
                kind,obj=next(iter(pr['field'].items()));t=obj['Expression']['SourceRef']['Entity'];assert obj['Property'] in [a['name'] for a in byname[t]['measures' if kind=='Measure' else 'columns']]
    total=sum(len(t['measures']) for t in byname.values());print(f'PASS: PBIP structural checks | {len(order)} pages | {vis_count} visuals | {len(byname)} tables | {total} measures');return dict(pages=len(order),visuals=vis_count,tables=len(byname),measures=total)
if __name__=='__main__':build(windows_root=r'C:\FIN360_AI\FIN360_Module5_Final')
