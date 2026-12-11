# FP&A interview preparation | Vijay Kumbhar

## CV content (use only after understanding the model)
**FIN360 AI — Financial Planning & Analysis Intelligence Platform | Academic portfolio**
- Analysed consolidated financial disclosures of Coromandel International, reconciling reported profitability, segment performance and working capital.
- Modelled driver-based budgets, static and flexible-budget variances, rolling forecasts and three financial scenarios using Excel and Python.
- Evaluated illustrative product contribution, break-even sales, constrained cost initiatives, working-capital sensitivities and capex NPV.
- Automated analytical reporting with SQL/SQLite, formula validation and Power BI project definitions.
Add Power BI report delivery only after successful local native refresh and verification. Do not claim employment, real company cost savings or an independently authored system if work was AI-assisted.

## 45-second introduction
I am Vijay Kumbhar, a finance postgraduate student at Welingkar Institute of Management with a B.Sc. (Hons.) Agriculture background. I have built a learning portfolio to connect financial analysis with practical business decisions. In my FP&A project, I used Coromandel's public consolidated results to analyse profitability and working capital, then created illustrative budgets, actual-versus-budget bridges and rolling scenarios. I also worked on contribution and capex calculations, using Excel, Python and SQL with reconciliation checks. I want to apply these skills in a finance role, continue learning and help explain business performance in simple financial terms.

## Technical questions and cross-questions
1. **What is FP&A?** Planning, forecasting, performance explanation and management decision support. **Follow-up:** Accounting records and reports historical transactions; FP&A uses the reported information to plan and explain performance.
2. **Budget vs forecast?** Budget is an approved target, forecast is latest expectation. **Follow-up:** Do not change the original budget just because a forecast changes.
3. **Why Coromandel?** Agricultural-inputs sector connects my agriculture background with finance. Public consolidated filings enable transparent case analysis. **Follow-up:** I do not have company internal budget or proprietary cost data.
4. **Why consolidated?** Reflects group entities, including subsidiaries. **Follow-up:** Standalone and consolidated figures cannot be mixed without reconciliation.
5. **FY26 revenue and PAT?** Revenue 31,479.54 crore and PAT 1,898.14 crore. Revenue grew about 30.70% while PAT declined. **Follow-up:** NACL acquisition affects comparability; growth isn't automatically organic.
6. **EBITDA in your model?** Revenue minus operating expense proxy excluding finance and D&A, before other income/JV/exceptionals. FY26 3,186.06 crore. **Follow-up:** This is a derived operating measure, not a directly reported company EBITDA.
7. **What is a variable cost?** Changes with activity; fixed cost is relatively stable within a relevant range. **Follow-up:** My company-level groupings are illustrative proxies; actual costs can be semi-variable.
8. **Why seasonal budgeting?** Activity varies across the year. I use prior H1 and H2 baselines, rather than dividing annual revenue equally. **Follow-up:** No actual monthly company data; model only supports half-year granularity.
9. **How is revenue budget calculated?** Prior same half-year revenue × (1 + growth). FY27 total 33,997.90 at assumed 8%. **Follow-up:** 8% is a teaching assumption, not company guidance.
10. **Why flex a budget?** Compare costs at actual activity using standard rates. **Follow-up:** I flex by revenue because verified volume and selling price are unavailable at consolidated level.
11. **What is favorable variance?** Revenue/profit actual minus budget; expense budget minus actual. **Follow-up:** A positive favorable number does not prove good decisions if quality or growth suffers.
12. **Explain H1 variance.** Revenue +426.76 crore favorable, EBITDA −502.24 adverse. Bridge: +85.91 revenue effect, −96.82 variable rate/mix, −491.32 fixed proxy. **Follow-up:** Revenue higher doesn't imply profit higher. Bridge decomposes math but does not establish causation.
13. **Why no volume/price company bridge?** Public data doesn't identify physical volumes and prices across all products. **Follow-up:** Use the separate synthetic product exercise to demonstrate exact price-volume-cost decomposition.
14. **What is rolling forecasting?** Update the forward horizon as actual periods close. My next 12 months covers October 2026–September 2027. **Follow-up:** Latest FY27 estimate includes actual H1; next12 does not.
15. **What is scenario planning?** Calculate alternative results with different growth/cost inputs. **Follow-up:** Bear/base/bull are assumed, not estimated probabilities or predictions.
16. **What is sensitivity?** Change one driver while holding others constant. **Follow-up:** +1 pp variable ratio on H2 base revenue lowers EBITDA by 162.61 crore.
17. **How do you measure segment margin?** Reported segment result / gross segment revenue. **Follow-up:** Intersegment revenue is eliminated at group level; don't add segment revenue to group sales.
18. **What is working capital?** Current assets less current liabilities in general; my operating proxy selects inventory, trade/subsidy receivables, trade payables and acceptances. **Follow-up:** Not the same as total net working capital.
19. **Explain inventory days.** Closing inventory divided by annual cost proxy × 365. **Follow-up:** Average inventory is often preferable; closing proxies can reflect seasonality.
20. **What is subsidy receivable risk?** Timing of collection can tie up cash. **Follow-up:** Total-revenue denominator is only a proxy, not a true collection period; subsidy policy and actual timing need verification.
21. **Cash release vs profit?** Faster collection can reduce working-capital funding without changing revenue/profit. **Follow-up:** My 1,018.31 crore sensitivity is not actual savings or an assured cash outcome.
22. **Contribution vs gross profit?** Contribution deducts variable costs; gross profit follows cost-of-sales accounting. **Follow-up:** They differ when fixed manufacturing costs are allocated to inventory.
23. **Break-even sales?** Fixed cost/contribution ratio; synthetic case INR 6.31 million. **Follow-up:** Constant mix, unit prices and costs required.
24. **How do you rank products when capacity is scarce?** Contribution per constrained resource hour, subject to demand and other constraints. **Follow-up:** Crop pack 385/hour vs nutrient 290/hour in synthetic case.
25. **How does the cost optimiser work?** Enumerates 16 combinations, selects feasible maximum annual savings. **Follow-up:** Savings are hypothetical independent benefits; real initiatives may overlap, need implementation and operational controls.
26. **What is NPV?** Discounted incremental cash inflows less initial outlay. **Follow-up:** Synthetic 100 investment and 30 annual cash flows for 5 years at 10% gives 13.72 crore, not company capex recommendation.
27. **Why positive NPV can still be risky?** Cash flows, timing and discount rates are uncertain. **Follow-up:** Sensitize or scenario-test assumptions, include tax and incremental working capital where relevant.
28. **What are your data controls?** Reconcile PBT/PAT, balance sheets, source coverage, variance bridges and formulas. **Follow-up:** Passing controls verifies selected model identities, not an independent audit or forecast success.
29. **How do Excel and Python interact?** Separate implementations based on same default inputs. **Follow-up:** Editing one does not update the other; explicitly reconcile after changes.
30. **Why SQL?** Structured repeatable queries for KPI and exception analysis. **Follow-up:** SQLite is a local database, not an enterprise data warehouse.
31. **How does Power BI work?** Import analytical CSVs and use uniquely named DAX measures on categorical views. **Follow-up:** Actual native visuals need refresh and validation in Desktop; no invented table relationships.
32. **What would you improve?** Obtain actual unit-level costs, monthly records, detailed volume/price/mix data, verified forecasting history, treasury/cash flow integration, independent validation and access controls. **Follow-up:** I would not fabricate missing company data.

## HR questions
**Why finance after agriculture?** Agriculture gave me a sector perspective on production, pricing and supply chains. Finance helps evaluate their business economics, working capital and investment decisions. This project combines both domains without claiming sector employment.
**Why hire you for FP&A?** I can demonstrate structured analysis, explain variances and learn the company's actual planning systems. My academic project is an example of the approach, not a substitute for professional experience.
**Did you use AI?** Yes. I used AI-assisted implementation and guidance; I must be able to explain and reproduce the calculations and verify assumptions myself.
**What is your weakness?** As a fresher, I need more experience with real monthly closes and company ERP planning. I am developing practical modeling and reporting skills and would welcome feedback.
**Tell me a challenge.** Use a real example from your own implementation (e.g. interpreting a source mismatch or verifying a variance bridge). Do not invent personal responsibilities.
