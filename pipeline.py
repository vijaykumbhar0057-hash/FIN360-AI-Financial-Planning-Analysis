from pathlib import Path
from contextlib import closing
import csv, json, math, sqlite3, itertools, html, os, tempfile
ROOT=Path(__file__).resolve().parent

def load(root,name):
    with (root/'data'/name).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if not rows:raise ValueError('Empty '+name)
    for r in rows:
        for k,v in r.items():
            try:r[k]=float(v)
            except (ValueError,TypeError):pass
            if isinstance(r[k],float) and not math.isfinite(r[k]):raise ValueError('Nonfinite '+k)
    return rows

def calculate(root=ROOT):
    root=Path(root); c=json.loads((root/'data/config.json').read_text()); h=load(root,'history.csv'); bal=load(root,'balance.csv'); seg=load(root,'segments.csv'); sources=load(root,'sources.csv'); products=load(root,'products.csv'); initiatives=load(root,'initiatives.csv'); checks=[]
    def check(name,condition,detail=''):
        if not condition:raise ValueError('FAIL: '+name+' '+str(detail))
        checks.append(dict(check_name=name,status='PASS',detail=str(detail)))
    def near(a,b,tol=.031):return abs(a-b)<=tol
    check('Configuration finite',all(isinstance(v,(int,float)) and math.isfinite(v) for v in c.values()))
    check('Tax and discount rates',0<=c['tax_rate']<1 and c['discount_rate']>0)
    check('Scenario growth ordering',-1<c['bear_growth']<=c['base_growth']<=c['bull_growth'])
    check('Scenario cost ordering',c['bear_cost_change']>=c['base_cost_change']>=c['bull_cost_change'])
    check('Positive days and project horizon',c['days']>0 and c['years']==int(c['years']) and c['years']>0)
    check('Nonnegative spending limits',min(c['capex_budget'],c['investment'],c['implementation_budget'],c['annual_savings'],c['unit_fixed_cost_inr'])>=0)
    check('Exact historical periods', [r['period'] for r in h]==['FY24','FY25','FY26','H1FY26','H1FY27'])
    check('Source coverage',all(r['source_id'] in {s['source_id'] for s in sources} for r in h+bal+seg))
    for r in h:
        p=r['period'];v=r['materials']+r['purchases']+r['inventory_change']+r['freight']; f=r['total_expenses']-v-r['finance']-r['da']; eb=r['revenue']-v-f
        check(p+' positive inputs',r['revenue']>0 and v>0 and f>=0)
        check(p+' PBT bridge',near(r['revenue']+r['other_income']-r['total_expenses']+r['jv']+r['exceptional'],r['pbt']))
        check(p+' PAT bridge',near(r['pbt']-r['tax'],r['pat']))
        r.update(variable_proxy=v,fixed_proxy=f,operating_ebitda=eb,ebitda_margin=eb/r['revenue'],pbt_margin=r['pbt']/r['revenue'],classification='PUBLISHED + DERIVED')
    a,b,d,prior,actual=h
    def subtract(x,y):return {k:x[k]-y[k] for k in ['revenue','variable_proxy','fixed_proxy','da','finance','other_income','operating_ebitda','pbt']}
    h2=subtract(d,prior)
    def plan(period,version,base,growth,ratio,fg,dg,ig):
        rev=base['revenue']*(1+growth); var=rev*ratio; fixed=base['fixed_proxy']*(1+fg); da=base['da']*(1+dg); interest=base['finance']*(1+ig); other=base['other_income']; ebitda=rev-var-fixed; pbt=ebitda-da-interest+other; tax=max(0,pbt)*c['tax_rate']
        check(version+' '+period+' valid drivers',rev>0 and 0<=ratio<=1 and min(fixed,da,interest)>=0)
        return dict(period=period,version=version,revenue=rev,variable_proxy=var,fixed_proxy=fixed,operating_ebitda=ebitda,ebitda_margin=ebitda/rev,da=da,finance=interest,other_income=other,pbt=pbt,tax=tax,pat=pbt-tax,classification='ILLUSTRATIVE')
    budget=[plan(p,'Original budget',base,c['budget_growth'],base['variable_proxy']/base['revenue']+c['budget_variable_ratio_change'],c['fixed_growth'],c['da_growth'],c['finance_growth']) for p,base in [('H1FY27',prior),('H2FY27',h2)]]
    scenarios=[];next_plans=[]
    for name in ['bear','base','bull']:
        # Current H1 growth not applied twice: H2 growth vs prior H2; current cost ratio as reference.
        ratio=actual['variable_proxy']/actual['revenue']+c[name+'_cost_change']
        q=plan('H2FY27',name.title(),h2,c[name+'_growth'],ratio,c['fixed_growth'],c['da_growth'],c['finance_growth']);scenarios.append(q)
        next_plans.append(plan('H1FY28',name.title(),actual,c[name+'_growth'],ratio,c['fixed_growth'],c['da_growth'],c['finance_growth']))
    b1,b2=budget; base=scenarios[1]; nextbase=next_plans[1]
    # Favorable-positive bridge, static -> flex -> actual. Classification is analytical, not actual cost behavior.
    flex_var=actual['revenue']*b1['variable_proxy']/b1['revenue']
    bridge=[dict(driver='Revenue change net of standard variable cost',impact_cr=(actual['revenue']-b1['revenue'])*(1-b1['variable_proxy']/b1['revenue'])),dict(driver='Variable cost rate / mix proxy',impact_cr=flex_var-actual['variable_proxy']),dict(driver='Fixed cost proxy',impact_cr=b1['fixed_proxy']-actual['fixed_proxy'])]
    check('Flexible EBITDA bridge',near(sum(x['impact_cr'] for x in bridge),actual['operating_ebitda']-b1['operating_ebitda'],1e-8))
    variance=[]
    for key in ['revenue','variable_proxy','fixed_proxy','operating_ebitda','pbt','pat']:
        sign=-1 if key in ['variable_proxy','fixed_proxy'] else 1
        variance.append(dict(metric=key,budget_cr=b1[key],actual_cr=actual[key],favorable_cr=sign*(actual[key]-b1[key]),variance_pct=sign*(actual[key]-b1[key])/abs(b1[key]) if b1[key] else None))
    outlook=[]
    for i,q in enumerate(scenarios):
        n=next_plans[i];outlook.append(dict(scenario=q['version'],fy27_revenue=actual['revenue']+q['revenue'],fy27_ebitda=actual['operating_ebitda']+q['operating_ebitda'],fy27_pbt=actual['pbt']+q['pbt'],fy27_pat=actual['pat']+q['pat'],next12_revenue=q['revenue']+n['revenue'],next12_ebitda=q['operating_ebitda']+n['operating_ebitda']))
    check('Rolling horizon distinct',base['period']=='H2FY27' and nextbase['period']=='H1FY28')
    wc=[]
    for i,r in enumerate(bal):
        hist=h[i+1];rev=hist['revenue'];cost=hist['materials']+hist['purchases']+hist['inventory_change'];days=c['days'];
        check(r['period']+' balance sheet',near(r['total_assets'],r['total_equity']+r['total_liabilities']))
        check(r['period']+' working capital denominators',cost>0 and r['current_liabilities']>0)
        wc.append(dict(period=r['period'],current_ratio=r['current_assets']/r['current_liabilities'],inventory_days=r['inventory']/cost*days,trade_receivable_days=r['trade_receivables']/rev*days,subsidy_days_proxy=r['subsidy_receivables']/rev*days,payable_days=r['trade_payables']/cost*days,acceptance_days_proxy=r['acceptances']/cost*days,operating_wc=r['inventory']+r['trade_receivables']+r['subsidy_receivables']-r['trade_payables']-r['acceptances'],cfo=r['cfo'],capex=r['capex'],cash_after_capex=r['cfo']-r['capex']))
    w=wc[-1];cost=d['materials']+d['purchases']+d['inventory_change'];
    savings=[dict(driver='Inventory',days_reduced=c['inventory_days_reduction'],cash_release_cr=cost/c['days']*c['inventory_days_reduction']),dict(driver='Trade receivables',days_reduced=c['receivable_days_reduction'],cash_release_cr=d['revenue']/c['days']*c['receivable_days_reduction']),dict(driver='Subsidy receivables proxy',days_reduced=c['subsidy_days_reduction'],cash_release_cr=d['revenue']/c['days']*c['subsidy_days_reduction'])]
    check('Working capital reduction feasible',all(0<=x['days_reduced']<=w[k] for x,k in zip(savings,['inventory_days','trade_receivable_days','subsidy_days_proxy'])))
    for r in seg:
        hist=next(x for x in h if x['period']==r['period']);r['segment_revenue_difference']=r['nutrient']+r['crop_protection']-r['intersegment']-hist['revenue'];check(r['period']+' segment revenue bridge (0.05 cr tolerance)',near(r['segment_revenue_difference'],0,.05),f'difference {r["segment_revenue_difference"]:.2f} cr; published consolidated total retained');r['gross_segment_total']=r['nutrient']+r['crop_protection'];r['crop_mix']=r['crop_protection']/r['gross_segment_total'];r['nutrient_margin']=r['nutrient_result']/r['nutrient'];r['crop_margin']=r['crop_result']/r['crop_protection']
    # Separate synthetic unit-cost case in INR; company-level figures in crore.
    unit=[]
    for r in products:
        q0,q1,p0,p1,k0,k1=[r[k] for k in ['budget_units','actual_units','budget_price','actual_price','standard_cost','actual_cost']];check(r['product']+' inputs',min(q0,q1,p0,p1,k0,k1,r['capacity_hours'])>0 and p0>k0 and p1>k1)
        budget_cm=q0*(p0-k0);actual_cm=q1*(p1-k1);volume=(q1-q0)*(p0-k0);price=q1*(p1-p0);cost=q1*(k0-k1)
        check(r['product']+' price volume cost bridge',near(budget_cm+volume+price+cost,actual_cm,1e-6));unit.append(dict(product=r['product'],budget_cm_inr=budget_cm,actual_cm_inr=actual_cm,volume_effect_inr=volume,price_effect_inr=price,cost_effect_inr=cost,contribution_per_unit=p1-k1,contribution_per_hour=(p1-k1)/r['capacity_hours']))
    fixed=c['unit_fixed_cost_inr']; rev=sum(r['actual_units']*r['actual_price'] for r in products);cm=sum(r['actual_cm_inr'] for r in unit);cmratio=cm/rev;be=fixed/cmratio
    cvp=[dict(fixed_cost_inr=fixed,revenue_inr=rev,contribution_inr=cm,contribution_ratio=cmratio,profit_inr=cm-fixed,break_even_sales_inr=be,margin_of_safety=(rev-be)/rev)]
    check('CVP break even',near(be*cmratio,fixed,1e-6))
    check('Initiative costs positive',all(r['implementation_cost']>0 and r['annual_saving']>=0 for r in initiatives))
    combos=[]
    for flags in itertools.product((0,1),repeat=len(initiatives)):
        cost=sum(r['implementation_cost']*f for r,f in zip(initiatives,flags));saving=sum(r['annual_saving']*f for r,f in zip(initiatives,flags));
        if cost<=c['implementation_budget']:combos.append(dict(selection=' + '.join(r['initiative'] for r,f in zip(initiatives,flags) if f) or 'None',cost_cr=cost,saving_cr=saving))
    combos.sort(key=lambda r:(-r['saving_cr'],r['cost_cr'],r['selection']));best=combos[0];check('Cost selection budget',best['cost_cr']<=c['implementation_budget']);check('Cost selection dominance',all(best['saving_cr']>=r['saving_cr'] for r in combos))
    cashflows=[dict(year=0,cashflow_cr=-c['investment'],pv_cr=-c['investment'])]+[dict(year=i,cashflow_cr=c['annual_savings'],pv_cr=c['annual_savings']/(1+c['discount_rate'])**i) for i in range(1,int(c['years'])+1)]
    npv=sum(r['pv_cr'] for r in cashflows);check('NPV annuity check',near(npv,-c['investment']+c['annual_savings']*(1-(1+c['discount_rate'])**-c['years'])/c['discount_rate'],1e-8))
    summary=[dict(metric=k,value=v) for k,v in {'fy26_revenue':d['revenue'],'fy26_pat':d['pat'],'fy26_growth':d['revenue']/b['revenue']-1,'h1_revenue_variance':actual['revenue']-b1['revenue'],'h1_ebitda_variance':actual['operating_ebitda']-b1['operating_ebitda'],'fy27_budget_revenue':sum(r['revenue'] for r in budget),'fy27_base_revenue':outlook[1]['fy27_revenue'],'next12_base_revenue':outlook[1]['next12_revenue'],'wc_cash_release':sum(r['cash_release_cr'] for r in savings),'selected_savings':best['saving_cr'],'capex_npv':npv,'capex_budget':c['capex_budget'],'capex_budget_vs_fy26':c['capex_budget']-bal[-1]['capex']}.items()]
    return dict(history=h,balance=bal,segments=seg,sources=sources,budget=budget,forecast=scenarios+next_plans,outlook=outlook,variance=variance,bridge=bridge,working_capital=wc,wc_actions=savings,unit_economics=unit,cvp=cvp,initiatives=combos,capex=cashflows,summary=summary,assumptions=[dict(parameter=k,value=v,classification='ILLUSTRATIVE') for k,v in c.items()],validation=checks)

def run(root=ROOT):
    root=Path(root);tables=calculate(root);out=root/'output';out.mkdir(exist_ok=True)
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    fd,tmp=tempfile.mkstemp(suffix='.sqlite',dir=out);os.close(fd)
    try:
        with closing(sqlite3.connect(tmp)) as db,db:
            for name,rows in tables.items():
                keys=list(rows[0]);types=['REAL' if all(isinstance(r[k],(float,int)) or r[k] is None for r in rows) else 'TEXT' for k in keys]
                db.execute('CREATE TABLE "'+name+'" ('+', '.join(f'"{k}" {t}' for k,t in zip(keys,types))+')');db.executemany('INSERT INTO "'+name+'" VALUES ('+','.join('?' for k in keys)+')',[tuple(r[k] for k in keys) for r in rows])
        os.replace(tmp,out/'fin360_m5.sqlite')
    finally:Path(tmp).unlink(missing_ok=True)
    parts=[]
    for name,rows in tables.items():
        def fmt(v):return html.escape(f'{v:,.4f}' if isinstance(v,float) else ('' if v is None else str(v)))
        parts.append(f'<section id="{name}"><h2>{name.replace("_"," ").title()}</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+fmt(v)+'</td>' for v in r.values())+'</tr>' for r in rows)+'</tbody></table></div></section>')
    nav=' '.join(f'<a href="#{k}">{k.replace("_"," ")}</a>' for k in tables)
    summary={r['metric']:r['value'] for r in tables['summary']};cards=''.join(f'<article><small>{k.replace("_"," ")}</small><strong>{summary[k]:,.2f} cr</strong></article>' for k in ['fy26_revenue','fy27_base_revenue','h1_ebitda_variance','wc_cash_release'])
    (out/'dashboard.html').write_text('<!doctype html><meta charset="utf-8"><title>FIN360 FP&A</title><style>body{font:15px system-ui;background:#eef3f8;color:#17334d;margin:0}header{background:#142c45;color:white;padding:28px}main{max-width:1400px;margin:auto;padding:24px}nav{display:flex;flex-wrap:wrap;gap:9px}a{color:#126e78}section,article{background:white;padding:18px;margin:14px 0;border-radius:8px}article strong{display:block;font-size:27px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:8px;border-bottom:1px solid #dae3eb;text-align:left;white-space:nowrap}th{background:#e5eef4}h2{font-size:19px}</style><header><h1>FIN360 AI | FP&A Intelligence</h1>Coromandel International • Historical disclosures + illustrative planning • INR crore except labelled unit case</header><main><div class="cards">'+cards+'</div><nav>'+nav+'</nav>'+''.join(parts)+'</main>',encoding='utf-8')
    print(f'PASS: {len(tables["validation"])} checks | {len(tables)} tables');return tables
if __name__=='__main__':run()
