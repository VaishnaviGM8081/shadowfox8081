ASSUMPTIONS — P1 Failed delivery triage

Calls I am making on the open points in the problem statement and in p1_delivery_attempts.csv.

Reading the data
Order by attempted_at, not file order. Rows are not chronological, e.g. SF1022 (12-03 row before 12-02 and 12-01), SF1019, SF2001, SF1007. "Latest attempt" always means the latest timestamp.
Exact duplicate rows count once. SF1001 appears twice with identical values (2026-12-01 13:05, CUSTOMER_UNREACHABLE). It is treated as 1 attempt.
Outcome text is normalised (trim, uppercase, spaces → _). SF2004 has  customer unreachable and is treated as CUSTOMER_UNREACHABLE.
Hub = hub of the latest attempt. Several shipments move between hubs (SF1004 PNQ-HADP → BLR-WHFD, SF1007, SF1017, SF1025). The evening list belongs to the hub that holds the parcel now.
Blank hub is shown as UNKNOWN, not dropped. SF2005 has no hub. It still gets a decision and appears under the UNKNOWN filter.
payment_mode / cod_amount do not affect the decision. They are inconsistent within shipments (SF1004 PREPAID → COD 1250 → COD 0; SF1008 PREPAID → COD; SF1021 COD 499 → 299). COD with amount 0 also appears (SF1001, SF1003, SF1005, SF1018, SF1028). The problem gives no rule for payment, so I don't invent one.
Which shipments are in the list
A shipment is done if its latest attempt is DELIVERED. It is left out of the triage list. SF1002, SF1006, SF1012, SF1015, SF1016, SF1019, SF1020, SF1022, SF1023 and SF2003 are excluded.
SF1015 counts as delivered. It was refused on 12-02 but delivered on 12-03, and the later delivery wins.
A failed attempt logged after a DELIVERED one is a contradiction → escalate to support. SF2002 was DELIVERED on 12-02 then CUSTOMER_UNREACHABLE on 12-03. We can't tell which is true, so a human checks.
Decision rules (first match wins)
Unknown outcome → escalate to support. SF2006 is LOST_IN_TRANSIT, which is not one of the four failure types in the brief.
Any DAMAGED attempt → escalate to support. Damaged takes priority over refused: SF1017 was refused twice, then DAMAGED on 12-03, and goes to support, not back to the seller. Also covers SF1009, SF1011, SF1024, SF1027, SF1028, SF1030 and SF2005.
Any REFUSED attempt (and not delivered later) → return to seller. SF1005 and SF1010 (unreachable 12-01, then refused 12-02).
"Retried at most 3 times" means 1 first attempt + 3 retries = 4 attempts max. Retries = failed attempts − 1. A shipment that has used all 3 retries (4 failed attempts) goes to return to seller. SF2001 has 4 unreachable attempts (12-01 to 12-04) → return to seller. SF1004 and SF1007 have 3 attempts (2 retries used), so the limit alone does not stop them.
2 or more ADDRESS_ISSUE attempts → escalate to support. A rider retrying doesn't fix a wrong address, so support must get a corrected address. SF1021 (12-01 and 12-02) and SF1007 (12-01 and 12-03) go to support. A single address issue (SF1004, SF1013, SF1014, SF1025, SF1026, SF1029) is retried.
Everything else → retry tomorrow. Remaining unreachable or single-address-issue shipments: SF1001, SF1003, SF1004, SF1008, SF1013, SF1014, SF1018, SF1025, SF1026, SF1029, SF2004.
Output
Every row shows the decision, the rule that fired, and the attempt count (e.g. "4 failed attempts, retry limit of 3 used").