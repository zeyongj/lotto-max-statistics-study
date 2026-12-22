# Data sources and provenance / 数据来源

| Item | Source | Retrieved |
| --- | --- | --- |
| 205 Lotto Max draws, 2025-01-03 to 2026-12-18 (`lotto_max_draws_raw.csv`) | lotteryguru.com, Lotto Max history pages 1–21 (`/canada-lottery-results/ca-lotto-max/ca-lotto-max-results-history?page=N`) | 2026-12-22 |
| Cross-check of 22 draws (all matched on 7 numbers + bonus) | Narcity / MTL Blog articles: 2026-12-18, 2026-12-08, 2026-12-04, 2026-11-10, 2026-09-11, 2026-07-21, 2026-06-09, 2026-04-28, 2026-04-14, 2026-02-03, 2026-01-27, 2025-12-16, 2025-11-25, 2025-09-09, 2025-08-26, 2025-07-22, 2025-05-13, 2025-03-25, 2025-03-18, 2025-01-14; lotteryextreme.com: 2026-11-06, 2025-05-16 | 2026-12-22 |
| Format change to 7 of 1–52, $6 for 4 lines, from the 2026-04-14 draw | OLG "LOTTO MAX: How to play"; about.olg.ca "The new LOTTO MAX is here"; CP24, 2026-04-07 | 2026-12-22 |
| Jackpot odds 1 in 33,446,140 per $6 play; any prize 1 in 5.8; draws Tue & Fri after 10:30 PM ET; ILC RNG | OLG "LOTTO MAX: How to play" | 2026-12-22 |
| Next draw: Tuesday 2026-12-22 | lotteryguru.com; Narcity article on the 2026-12-18 draw | 2026-12-22 |

Notes
- Official operator pages could not be used for bulk download: PlayNow (BCLC) requires device location; OLG's past-results page refused automated access from this environment.
- No accessible bulk archive was found for 2019-05 to 2024-12 (the earlier part of the 7-of-50 format). Extending the data there is the main open improvement.
- Rows were transcribed automatically from the aggregator pages and validated by script: 7 distinct sorted numbers in range, distinct bonus, Tuesday/Friday dates, no missing draw dates.
- Era split: E50 = draws before 2026-04-14 (numbers 1–50); E52 = from 2026-04-14 (numbers 1–52).

说明：官方网站无法批量获取（PlayNow 需要定位，OLG 拒绝自动访问）；主数据来自聚合网站，并用第二来源核对了 22 期，全部一致。2019–2024 年的数据暂时没有找到可批量获取的公开来源。


## Full history (v2), added 2026-12-22
| File | Source |
| --- | --- |
| `lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv` | Merged, 794 draws; `source` and `note` columns per row |
| `lottizen/2019.csv` … `2022.csv` | lottizen.com/canada/lotto-max/results/YYYY (Leo's chosen reference), retrieved 2026-12-22 |
| `user_supplied_2019_2023.csv` | Pasted by Leo, source unknown, main numbers only. **Not used directly**: 39-draw block 2022-09-27..2023-02-07 is wrong; 5 single-number differences |
| `user_supplied_2023_2024.csv` | Pasted by Leo, source unknown; matches lottizen 2023 and 2024 exactly |
| `lotto_max_draws_raw.csv` | lotteryguru.com 2025–2026; matches lottizen 2025 and 2026 exactly |

Disputed rows (archive values kept, flagged in `note`):
- 2020-01-14, 2020-03-06, 2020-07-28: user table and lotteryextreme.com agree with each other and differ from lottizen by one number.
- 2020-08-18: user table differs from lottizen by one number; no third source found.
- 2021-10-29: lottizen and lotteryextreme agree; user table wrong.
Third-source checks of the 39-draw block: lotteryextreme.com (2022-09-27, 2022-10-28, 2022-11-15, 2022-11-29, 2022-12-02) and Narcity (2023-01-03, 2023-01-20) all agree with lottizen.
Spot checks of the user table elsewhere against lotteryextreme.com (2020-06-05, 06-23, 10-09, 11-06, 11-17, 11-24; 2021-01-01, 02-05, 05-21, 07-23, 08-20, 11-02, 12-31) all agree.
