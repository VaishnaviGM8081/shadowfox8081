## How to run
pip install -r requirements.txt && streamlit run app.py

URL: [http://localhost:8501](http://localhost:8501)

## My first prompt
[PLACEHOLDER — I will paste my exact first prompt here. Do not invent or write anything in this section.]

## Assumptions I made
- Sort attempts chronologically by `attempted_at` and remove exact duplicates (SF1001); normalize outcome text (SF2004).
- Display blank hubs as UNKNOWN (SF2005); display the hub from the latest attempt.
- Exclude a shipment as delivered only when its latest attempt is DELIVERED; a failed attempt after delivery is a contradiction (SF2002).
- Escalate unknown outcomes (SF2006). DAMAGED takes priority over REFUSED (SF1017); REFUSED shipments return to seller (SF1005, SF1010).
- Four failed attempts use all three retries and return to seller (SF2001); two or more address issues escalate (SF1007, SF1021).
- `payment_mode` and `cod_amount` do not affect decisions.

## One thing the AI got wrong and how I caught it
[PLACEHOLDER — Fill this in.]

## One bug I hit and how I fixed it
[PLACEHOLDER — Fill this in.]

## What I would do with more time
- Add unit tests for each decision rule using the shipment IDs in ASSUMPTIONS.md.
- Flag inconsistent payment data, such as SF1004 PREPAID → COD and COD with amount 0.
- Show per-shipment attempt history on click.
- Read the evening's run date instead of using all attempts.
