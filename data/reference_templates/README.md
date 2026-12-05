# Reference templates (D6-D8): NOT DATA YET

The uploaded files contain **no** vessel particulars, sea distances, port draft limits, port charges, waiting times or demurrage
rates. These three templates give the optimizer / landed-cost layer a fixed schema to read. Everything except the keys
(vessel classes, Baltic index names, port names) and the measured cargo figures in D8 is **blank on purpose**.

Rules for filling them:
1. Every filled row must set `value_provenance` to one of: measured | forecast | assumed, and name a `source` (document, URL or 'team assumption').
2. `assumed` values must be shown as assumptions in the dashboard and in the SIH report; never present them as measured data.
3. Keep units exactly as the column names say (tonnes, metres, knots, USD per day, nautical miles).
4. `tests/test_final_dataset.py` fails if a filled row has no provenance or no source.

Row keys: D6 = vessel_class; D7 = (origin_port, destination_port, commodity); D8 = destination_port.
Origins in D7 are the ones named in the project description (Newcastle, Richards Bay) plus Indonesia; add rows as the team's scope settles.
