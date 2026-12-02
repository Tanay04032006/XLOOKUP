# AI Sales Prospecting & Outreach Tracker

An Excel portfolio project for qualifying retail and consumer-goods accounts, then using public company research to draft outreach. It contains **20 researched companies**, **8 priority accounts**, and **24 GPT-drafted messages**. These are sample drafts, with no recipient contact details or messages sent.

[Download the Excel workbook](Sales_Prospecting_Tracker.xlsx)

## Walk through the workbook

1. **Summary** shows the ranked shortlist, draft coverage, and a native Excel PivotTable that counts P1 and P2 accounts by industry.
2. **Tracker** looks up company and scoring data by account ID using exact-match `XLOOKUP`. Change the weights or the P1 cutoff, then refresh the PivotTable in Excel. The priority list recalculates immediately. An amber draft count shows a priority account with fewer than three prepared messages.
3. **Research** holds the reported fiscal period, currency, company size, business signal, and primary source links. The size metric is annual revenue or sales in billions, using the publisher's reported currency and fiscal year. This is a dated research snapshot, with FY2025 and FY2026 periods shown as reported.
4. **Outreach** contains an initial email and two follow-ups for each default priority account. Filter by ID and edit the status as drafts are reviewed. Follow-ups suggest next steps without adding new company facts.

Use a current desktop version of Excel for `XLOOKUP` and PivotTable refresh.

## Scoring

`Score = 20 × (0.50 × channel fit + 0.30 × signal fit + 0.20 × scale)` by default. All three inputs use a 1–5 scale. P1 contains the top eight accounts by default, with ties settled by account ID.

| Input | Guidance |
| --- | --- |
| Channel fit | Analyst rating. 5 is a direct fit for store or field-sales execution, 3 is an adjacent or narrower fit, and 1 is outside the target workflow. |
| Signal fit | Analyst rating. 5 is a direct workflow trigger, 4 supports a specific outreach angle, 3 provides general context, and 1 gives little basis for personalization. |
| Scale | 1 below 5B, 2 from 5B, 3 from 10B, 4 from 20B, and 5 from 50B. The same bands are applied to each reported currency without conversion. |

Scores express a prospecting hypothesis for the sample sales workflow. The public signal, sourced size, and analyst fit ratings are visible separately.

## Reproduce the AI workflow

```sh
python3 outreach.py prompt A09
python3 outreach.py audit
```

Paste the first command's output into GPT or Claude for a new draft. To work on a different account, use its ID and supply a target function with `--role` if needed. There is no API key or dependency required for the prompt and audit commands. The saved examples in `outreach.json` use GPT drafts reviewed against the company sources.

The audit verifies that every default priority account has three drafts, each opening uses the approved signal verbatim, and the rest of the copy adds no digits or recipient addresses. The written review in each sequence records what was checked against the source and why the proposed next step fits. The automated check cannot prove that arbitrary prose is factually supported. Review fresh drafts against the cited source before marking them ready.

`accounts.json` holds the research snapshot in this order: ID, company, industry, fiscal year, currency, annual sales or revenue in billions, approved signal, financial source URL, optional separate signal source URL, channel fit, and signal fit.
