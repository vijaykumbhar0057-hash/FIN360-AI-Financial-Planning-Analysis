import json, tempfile, shutil, unittest, sqlite3, math
from pathlib import Path
from contextlib import closing
import pipeline, build_powerbi, verify_workbook, run_sql, install
ROOT=Path(__file__).resolve().parents[1]
class TestModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.t=pipeline.calculate(ROOT)
    def test_history_count(self):self.assertEqual(len(self.t['history']),5)
    def test_fy26_revenue(self):self.assertAlmostEqual(self.t['history'][2]['revenue'],31479.54)
    def test_pbt_identity(self):
        for r in self.t['history']:self.assertAlmostEqual(r['pbt'],r['revenue']+r['other_income']-r['total_expenses']+r['jv']+r['exceptional'],delta=.031)
    def test_pat_identity(self):
        for r in self.t['history']:self.assertAlmostEqual(r['pat'],r['pbt']-r['tax'],delta=.031)
    def test_budget_seasonality(self):self.assertAlmostEqual(sum(r['revenue'] for r in self.t['budget']),31479.54*1.08)
    def test_budget_ebitda(self):
        for r in self.t['budget']:self.assertAlmostEqual(r['operating_ebitda'],r['revenue']-r['fixed_proxy']-r['variable_proxy'])
    def test_forecast_scenarios(self):self.assertEqual(len(self.t['forecast']),6)
    def test_forecast_roll(self):
        for r in self.t['outlook']:
            f=[x for x in self.t['forecast'] if x['version']==r['scenario']];self.assertAlmostEqual(r['next12_revenue'],sum(x['revenue'] for x in f))
    def test_variance_sign(self):self.assertLess(next(r['favorable_cr'] for r in self.t['variance'] if r['metric']=='variable_proxy'),0)
    def test_bridge(self):self.assertAlmostEqual(sum(r['impact_cr'] for r in self.t['bridge']),next(r['favorable_cr'] for r in self.t['variance'] if r['metric']=='operating_ebitda'))
    def test_balance(self):
        for r in self.t['balance']:self.assertAlmostEqual(r['total_assets'],r['total_equity']+r['total_liabilities'],delta=.031)
    def test_segment_tolerance(self):self.assertAlmostEqual(self.t['segments'][2]['segment_revenue_difference'],.04)
    def test_working_capital(self):self.assertAlmostEqual(self.t['working_capital'][1]['cash_after_capex'],17.07)
    def test_wc_release(self):self.assertAlmostEqual(sum(r['cash_release_cr'] for r in self.t['wc_actions']),1018.3055342465753)
    def test_unit_bridge(self):
        for r in self.t['unit_economics']:self.assertAlmostEqual(r['actual_cm_inr']-r['budget_cm_inr'],sum(r[k] for k in ['volume_effect_inr','price_effect_inr','cost_effect_inr']))
    def test_break_even(self):
        r=self.t['cvp'][0];self.assertAlmostEqual(r['break_even_sales_inr']*r['contribution_ratio'],r['fixed_cost_inr'])
    def test_optimization(self):self.assertEqual(self.t['initiatives'][0]['saving_cr'],20);self.assertLessEqual(self.t['initiatives'][0]['cost_cr'],12)
    def test_npv(self):self.assertAlmostEqual(sum(x['pv_cr'] for x in self.t['capex']),13.723603082253423)
    def test_workbook(self):self.assertEqual(verify_workbook.verify(ROOT)['comparisons'],140)
class TestIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.root=self.base/'FIN360_Module5_Final';shutil.copytree(ROOT/'data',self.root/'data');shutil.copytree(ROOT/'powerbi/templates',self.root/'powerbi/templates');shutil.copytree(ROOT/'sql',self.root/'sql')
    def tearDown(self):self.tmp.cleanup()
    def bad_config(self,key,value):
        p=self.root/'data/config.json';c=json.loads(p.read_text());c[key]=value;p.write_text(json.dumps(c));self.assertRaises(ValueError,pipeline.calculate,self.root)
    def test_bad_tax(self):self.bad_config('tax_rate',1.2)
    def test_invalid_scenario(self):self.bad_config('bear_growth',.9)
    def test_negative_budget(self):self.bad_config('implementation_budget',-1)
    def test_invalid_days(self):self.bad_config('inventory_days_reduction',900)
    def test_database_repeat(self):
        pipeline.run(self.root);pipeline.run(self.root);db=self.root/'output/fin360_m5.sqlite'
        with closing(sqlite3.connect(db)) as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM history').fetchone()[0],5);self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        self.assertEqual(len(run_sql.run(self.root)),12);db.unlink();self.assertFalse(db.exists())
    def test_native_project(self):
        target=self.base/'pbi';r=build_powerbi.build(self.root,target,windows_root=r'C:\FIN360_AI\FIN360_Module5_Final');self.assertEqual(r,dict(pages=10,visuals=40,tables=18,measures=38))
        b=json.loads((target/'FIN360_Module5_FPA.SemanticModel/model.bim').read_text());names={c['name'].casefold() for t in b['model']['tables'] for c in t['columns']};measures=[m['name'].casefold() for t in b['model']['tables'] for m in t['measures']];self.assertFalse(names.intersection(measures));self.assertEqual(len(measures),len(set(measures)));self.assertTrue(all('C:\\FIN360_AI\\FIN360_Module5_Final\\output\\' in t['partitions'][0]['source']['expression'][1] for t in b['model']['tables']))
    def test_launcher_preserves_other_modules(self):
        launch=self.base/'FIN360_Launcher';launch.mkdir();(launch/'modern_gui.py').write_text('# sentinel');cfg=launch/'modules.local.json';prior={'4':{'dashboard':['old.html']},'8':{'guide':['old.md']}};cfg.write_text(json.dumps(prior));self.assertTrue(install.register(self.base));new=json.loads(cfg.read_text());self.assertEqual({k:v for k,v in new.items() if k!='5'},prior);self.assertEqual(new['5'],install.ENTRY);self.assertTrue(list((self.base/'FIN360_Launcher_Backups').glob('*.json')));self.assertTrue(install.register(self.base));self.assertEqual(len(list((self.base/'FIN360_Launcher_Backups').glob('*.json'))),1);self.assertEqual((launch/'modern_gui.py').read_text(),'# sentinel')
    def test_custom_entry_preserved(self):
        l=self.base/'FIN360_Launcher';l.mkdir();(l/'modern_gui.py').write_text('# test');c=l/'modules.local.json';c.write_text('{"5":{"guide":["custom.md"]}}');before=c.read_bytes();self.assertFalse(install.register(self.base));self.assertEqual(c.read_bytes(),before)
    def test_no_launcher(self):self.assertFalse(install.register(self.base))
    def test_missing_source(self):
        p=self.root/'data/history.csv';p.write_text(p.read_text().replace(',FY25\n',',INVALID\n',1));self.assertRaises(ValueError,pipeline.calculate,self.root)
if __name__=='__main__':unittest.main()
