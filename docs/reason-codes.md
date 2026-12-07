# Downtime reason codes

The master list of why machines stop. Every downtime record will point at one of these codes,
so the list has to stay stable, unambiguous and meaningful for years.

- **Owner:** Jeremiah Lant, with changes agreed with his manager.
- **Where it lives:** the portal admin (source of truth after the first load). The public list is
  at the portal's home page.
- **Seed data:** `apps/portal/data/reason_categories.csv` and `reason_codes.csv`, loaded with
  `just import-codes`.

## How a code is built

```
MEC-JAM
│   └── reason: 2-10 uppercase letters or digits
└────── category: 3 uppercase letters
```

Codes are readable on their own, sort by category, and leave room to add reasons without
renumbering anything.

## Downtime types (how time counts in OEE)

Each category has one downtime type. This is the most important decision in the list, because
it decides whether lost time lowers a machine's availability.

| Type | Counts against availability? | Examples |
| --- | --- | --- |
| Not scheduled | No: excluded from OEE entirely | No orders, holiday, shutdown |
| Planned stop | No: excluded from planned production time | Breaks, meetings, PM |
| Setup / changeover | **Yes**, although it is planned | Job changeover, roll change |
| Unplanned | Yes | Breakdowns, jams, waiting on material |

Counting changeovers against availability follows the standard OEE definition (setup and
adjustment is one of the six big losses) and keeps changeover reduction visible as a target.
**Confirm this with management**: some plants exclude changeovers, and the choice changes every
availability figure.

## The list

| Category | Type | Codes |
| --- | --- | --- |
| NSH Not scheduled | Not scheduled | NSH-NOSCHED |
| PLN Planned stop | Planned stop | PLN-BREAK, PLN-PM, PLN-MEETING |
| SET Setup and changeover | Setup | SET-CHANGE, SET-ROLL, SET-TRUEUP |
| MEC Mechanical | Unplanned | MEC-FAIL, MEC-JAM, MEC-CRASH |
| ELC Electrical and controls | Unplanned | ELC-FAIL, ELC-CTRL |
| MAT Material | Unplanned | MAT-WAIT, MAT-DEFECT |
| LAB Labor | Unplanned | LAB-NOOP |
| QUA Quality | Unplanned | QUA-HOLD |
| OTH Other | Unplanned | OTH-OTHER (note required) |

## Mapping from the legacy downtime database

| Legacy | Legacy description | New code | Note |
| --- | --- | --- | --- |
| CHG | Changeover | SET-CHANGE | Moves from "Planned" to Setup: now counts against availability |
| BRK | Scheduled break / lunch | PLN-BREAK | |
| PM | Preventive maintenance | PLN-PM | |
| MECH | Mechanical breakdown | MEC-FAIL | |
| ELEC | Electrical / controls | ELC-FAIL | Legacy combined both; history cannot be split |
| JAM | Jam / minor stoppage | MEC-JAM | |
| MAT | Waiting on material | MAT-WAIT | |
| OPR | No operator | LAB-NOOP | |
| QC | Quality check / hold | QUA-HOLD | |
| OTH | Other (see notes) | OTH-OTHER | Note now required |

Codes seen in other legacy programs, mapped tentatively until their meaning is confirmed:
crash → MEC-CRASH, true-up → SET-TRUEUP, not scheduled → NSH-NOSCHED, master roll change →
SET-ROLL. Add each as a legacy alias (with its program as the source) once confirmed.

The legacy mappings are kept accessible in the admin to translate historical data, and are not shown on the public webpage.


## Open questions

1. Do changeovers count against availability? (See above.)
2. What exactly are **crash** and **true-up**? Ask operators and maintenance; adjust the names,
   descriptions or categories before the codes are used for real data.
3. Are minor stops (MEC-JAM) recorded as downtime, or later treated as a performance loss?
4. Which legacy programs use the other codes, so they can be recorded as aliases?

## Changing the list

1. Propose the change (new code, rename, deactivation) and agree it with the manager.
2. Make it in the admin. History records who changed what and when.
3. **Never delete.** Deactivate a code that is no longer used; old records still point at it.
4. A code's identifier and category never change. To "rename" one, deactivate it and add a new
   code, then add a legacy alias if old data needs translating.
