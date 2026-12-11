"""Check the packaged Excel default snapshot against freshly calculated Python data.
Uses only Python's standard library; does not invoke Excel or overwrite the workbook.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import math
import pipeline
ROOT=Path(__file__).resolve().parent
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def expected(root):
    t=pipeline.calculate(root); out=[]
    for r in t['history']:
        for k in ('variable_proxy','fixed_proxy','operating_ebitda','ebitda_margin','pbt_margin'):out.append((f"{r['period']} {k}",r[k]))
    for r in t['budget']:
        for k in ('revenue','variable_proxy','fixed_proxy','operating_ebitda','pbt','pat'):out.append((f"Budget {r['period']} {k}",r[k]))
    for v in ('Bear','Base','Bull'):
        for p in ('H2FY27','H1FY28'):
            r=next(x for x in t['forecast'] if x['period']==p and x['version']==v)
            for k in ('revenue','variable_proxy','operating_ebitda','pbt','pat'):out.append((f'{p} {v} {k}',r[k]))
    for r in t['outlook']:
        for k in list(r)[1:]:out.append((r['scenario']+' '+k,r[k]))
    for r in t['variance']:out.append((r['metric']+' variance',r['favorable_cr']))
    for r in t['bridge']:out.append((r['driver'],r['impact_cr']))
    for r in t['working_capital']:
        for k in list(r)[1:]:out.append((r['period']+' '+k,r[k]))
    for r in t['wc_actions']:out.append((r['driver'],r['cash_release_cr']))
    for r in t['unit_economics']:
        for k in list(r)[1:]:out.append((r['product']+' '+k,r[k]))
    out.append(('Selected savings',t['initiatives'][0]['saving_cr']))
    out.append(('Capex NPV',sum(r['pv_cr'] for r in t['capex'])))
    for k,v in t['cvp'][0].items():out.append(('CVP '+k,v))
    return out

def verify(root=ROOT):
    root=Path(root); comparisons=expected(root)
    with ZipFile(root/'FIN360_Module5_Final_Master.xlsx') as z:
        if z.testzip():raise ValueError('Excel ZIP integrity failure')
        book=ET.fromstring(z.read('xl/workbook.xml'));names=[x.get('name') for x in book.findall('s:sheets/s:sheet',NS)]
        if len(names)!=20 or names[-1]!='Validation':raise ValueError('Unexpected default workbook structure')
        errors=[];formulas=0; validation=None
        for n in z.namelist():
            if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'):
                s=ET.fromstring(z.read(n));formulas+=len(s.findall('.//s:f',NS));errors.extend((n,c.get('r')) for c in s.findall('.//s:c',NS) if c.get('t')=='e')
                if n=='xl/worksheets/sheet20.xml':validation={c.get('r'):(c.findtext('s:v',namespaces=NS),c.findtext('s:f',namespaces=NS)) for c in s.findall('.//s:c',NS)}
        if errors:raise ValueError('Stored formula errors: '+str(errors))
        if validation is None:raise ValueError('Missing Validation sheet')
        for i,(label,value) in enumerate(comparisons,4):
            if validation[f'A{i}'][0]!=label:raise ValueError('Validation label mismatch at row '+str(i))
            for col in ('B','C'):
                if not math.isclose(float(validation[f'{col}{i}'][0]),value,rel_tol=0,abs_tol=1e-6):raise ValueError('Workbook default snapshot differs from current Python inputs: '+label+'; restore defaults or reconcile edited model in Excel.')
            if validation[f'E{i}'][0]!='PASS' or not validation[f'B{i}'][1] or not validation[f'E{i}'][1]:raise ValueError('Invalid validation formula at '+str(i))
        if sum(v[0]=='PASS' for v in validation.values())!=len(comparisons):raise ValueError('Unexpected comparison count')
    print(f'PASS: {len(names)} worksheets | {formulas} formulas | {len(comparisons)} cached Excel-to-Python comparisons | zero stored formula errors')
    return dict(sheets=len(names),formulas=formulas,comparisons=len(comparisons))
if __name__=='__main__':verify()
