# Code for Table 4 of "The Impact of Generative AI on Critical Thinking"

Lee, Sarkar, Tankelevitch, Drosos, Rintel, Banks and Wilson, CHI '25 (2025), https://doi.org/10.1145/3706598.3713778.
The authors published the paper and its questionnaire, and neither the answers nor any code. This folder holds code written from the paper.
**It has never run on the authors' answers.** It ran only on made-up files that test it.
What was improved and how it was checked: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## What each file does

- `code/prepare.R`: from the answers to one row per example: exclusions, task types, high-risk occupations, the two scales, base levels.
- `code/models.R`: one logistic and six linear regressions with a random intercept per respondent (lme4), and the Benjamini-Hochberg correction over the 98 terms.
- `code/run.R`: runs both and writes the tables.
- `code/compare.R`: compares the result with the printed Table 4 (`inputs/printed_table4.csv`, `inputs/printed_table4_header.csv`).
- `code/printed_checks.R`: checks of the paper's printed numbers against each other. Needs no answers. Result: `out/checks_printed.txt`.
- `code/parse_table4.py`: how Table 4 was read from the text of the paper.
- `test/`: the tests, on made-up files that are deleted at the end. Result: `test/RESULT.txt`.
- `out/choices.tsv`: every choice the paper leaves open. `out/places.tsv`: where materials were searched for.

## Run

R 4.4.0 with lme4 1.1-35.3. The tests also need Python 3 with numpy, pandas, scipy and statsmodels. From this folder:

    Rscript code/printed_checks.R
    python3 test/run_tests.py
    Rscript code/run.R participants.csv examples.csv result
    Rscript code/compare.R result inputs

`run.R` writes `table4.csv` (the layout of Table 4), `table4_cells.csv`, `table4_header.csv` (N, answers, R squared, messages of lme4),
`counts.csv` (every count beside the one the paper prints) and `switches.txt`.

## The two input files

Answers are the letters and numbers of the questionnaire, Appendix A.1 of the paper (PDF pages 19 to 22).

`participants.csv`, one line per respondent:

| Column | Content |
|---|---|
| participant_id | any label |
| low_quality | 1 if the authors excluded the respondent for low-effort answers, else 0 |
| age, gender, occupation | letter of the answer to A.1.2, items 2, 3 and 6 |
| occupation_hand | `high` or `low`, only for occupation x (Other), where empty means low |
| reflect_a to reflect_d | 1 to 5, A.1.2 item 7 |
| trust_a to trust_f | 1 to 5 as answered, A.1.2 item 8 |

`examples.csv`, one line per example of use:

| Column | Content |
|---|---|
| participant_id, example | the respondent, and 1 to 3 |
| insufficient_detail, duplicate_or_not_genai | 1 if the authors removed the example for that reason, else 0 |
| task_option | letter of the answer to A.1.1 item 2 |
| task_type_hand | `creation`, `information` or `advice`: the type the authors gave the example. Needed for option k (Other). For the other options, empty means the type of the option picked |
| effort_a to effort_f | 1 to 5, A.1.1 item 3; empty for N/A |
| critical_thinking | `yes` or `no`, A.1.1 item 6 |
| conf_self, conf_ai, conf_eval | 1 to 5, A.1.1 item 11 a, b and c |

## Switches

`switch=value` after the output folder. The first value is the default.

- `trust_d=reversed` or `as_is`: the trust item worded against trust.
- `z_over=respondents` or `examples`: over what the two scales are standardised.
- `nagq=1` or up to `25`: quadrature points of the logistic model (1 is the Laplace approximation).
- `linear=reml` or `ml`: estimator of the linear models.
- `p=wald` or `lrt`: Wald test with the normal distribution, or likelihood-ratio test.

## How to get the answers

Only the authors hold them. The paper does not say whether they can be shared. The first author's address is on its first page.
