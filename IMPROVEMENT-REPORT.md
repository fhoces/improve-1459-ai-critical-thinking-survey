# Improvement report: generative AI and critical thinking, a survey of knowledge workers

| | |
|---|---|
| Study | The Impact of Generative AI on Critical Thinking: Self-Reported Reductions in Cognitive Effort and Confidence Effects From a Survey of Knowledge Workers |
| Authors | Hao-Ping (Hank) Lee, Advait Sarkar, Lev Tankelevitch, Ian Drosos, Sean Rintel, Richard Banks and Nicholas Wilson, 2025 |
| Version used | The CHI '25 article, https://doi.org/10.1145/3706598.3713778 |
| Census score before | 3 of 7: code and data not published; the questionnaire is printed, the answers are not |
| Census score after | 4 of 7: code written from the paper, never run on the survey's answers; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), plan and build, and a second agent on the same model for the check, under the census project's improvement protocol |
| Cost | 3.04 dollars at API list prices: 1.72 for the searches, the code and its checks and 1.32 for the second check and this repository |

## 1. Summary
The paper prints its questionnaire and its results, and gives neither the answers nor the code. This repository adds code that goes from the
answers to the paper's Table 4, and checks of the printed numbers against each other. **The code has never run on the authors' answers.** The new score means that the
method now exists as code, not that the result was reproduced.

## 2. What the authors published
The article, with the questionnaire in Appendix A.1 and the codebook of the free-text answers in Table 5. It has no statement on data or
code. Searched on 22 and 23 December 2026 (full list in `out/places.tsv`):

- DataCite, GitHub, Zenodo, Figshare, Hugging Face, OSF, Crossref: nothing for this paper.
- The first author's page, the Microsoft Research page of the paper, and the pages of three other authors: no data or code.
- Not seen: the publisher's page, which refuses scripts. It may list a supplementary file. The paper mentions none. Harvard Dataverse's own
  search also refused; DataCite covers its deposits.

## 3. What was improved
Everything is in `improved/`.

- **The chain in code** (`code/prepare.R`, `code/models.R`, `code/run.R`). Two files of answers, laid out as the printed questionnaire, become one
  logistic and six linear regressions with a random intercept per respondent, with the p-values corrected over the 98 terms.
- **Open choices as switches.** Five choices the paper leaves open can be changed when the code is run.
- **Targets for a holder of the answers.** `inputs/` holds the 98 printed cells of Table 4, and `code/compare.R` makes the comparison. Each
  count the paper prints on the way (responses, respondents, examples, task types) is written beside the count obtained.
- **Checks of the printed numbers** (`code/printed_checks.R`). They need no answers. They settle one open point: the printed p-values
  are already corrected, over the seven models together. They suggest an answer to another: the 6 examples missing from the main model match the
  2 respondents who preferred not to give their gender. That is an inference.

## 4. How it was checked
Run by the agent that wrote the code, and again in a separate copy by a second agent that did not write it. The second agent also reread the
paper and corrected one thing: a task type given by the authors for an example was ignored unless the option picked was "Other". It is now used
and counted. No number in this report changed.

| Check | Result |
|---|---|
| Table 4 as read: 98 cells, stars against p-values, answers against N | passed |
| Shares of examples with less effort (text, PDF page 12) from the counts of Table 4 | passed, 6 of 6 |
| Threshold of 0.007 (PDF page 7) from the largest significant p-value: 0.046 x 15 / 98 = 0.0070 | passed |
| Examples kept: 957 less 11 less 11 is 935 | **differs**: the paper prints 936 |
| Base levels are the most common ones (PDF page 6) | **differs for occupation**: four of the five high-risk groups already hold 176 of 319 respondents (Table 3), and Table 4 uses low risk as the base. The other rows of the table do not depend on this |
| The chain on made-up files: runs, and planted effects come back | passed |
| The seven models against a second calculation in Python that shares no code | passed: 98 coefficients, standard errors and corrected p-values |
| Default settings of the logistic model against a third calculation by the second agent (own Laplace approximation, R squared, likelihood-ratio test) | passed |
| The same threshold if the correction were made model by model: 0.046 x 4 / 14 = 0.013 for the main model, against 0.007 printed | speaks against a correction model by model |
| Exclusions, task types and scales counted by hand on a made-up file | passed |
| Each switch changes the output; eight kinds of wrong input stop the run | passed |
| The comparison script: printed table against itself, then moved values | passed |

No result of the paper was compared with a result of this code: that needs the answers.

## 5. What it does not do
- It does not reproduce or confirm the main result (-0.69 per point of confidence in AI, Table 4).
- It does not cover the coding of the free-text answers (section 4.3, section 5.2 and Table 5).
- It does not replace the judgements of the authors: which answers were too poor to keep, and the type of a task marked "Other". They are
  columns the holder of the data must fill.
- It takes no view on whether the association is causal. The authors say their analysis does not establish causation (PDF page 14).

## 6. Choices the paper does not state
Seventeen are listed in `out/choices.tsv`, with the options and the reasons. The ones that matter:

- **Task type:** the option the respondent picked, unless the holder of the answers gives the type the authors assigned.
- **Trust scale:** the mean of six items, with the item worded against trust turned around.
- **Estimators and test:** the defaults of the R package lme4 and a Wald test. The paper names no software. The printed p-values may
  rest on another test, so they are a weaker target than the coefficients.
- **R squared:** the paper gives no formula. The conditional R squared of Nakagawa and Schielzeth is used.
- **Examples dropped from the main model:** those of respondents with no gender or age given.

## 7. How to get the data
The authors hold the answers of the 319 respondents. No deposit was found, and the paper does not say whether they can be shared. The first author's
address is on the first page of the article. Nothing was requested or obtained. The repository holds no data.

## 8. How to run it
R 4.4.0 with lme4 1.1-35.3; Python 3 with numpy, pandas, scipy and statsmodels for the tests.
From the folder `improved/`:

    Rscript code/printed_checks.R
    python3 test/run_tests.py          # made-up files, about three minutes
    Rscript code/run.R participants.csv examples.csv result
    Rscript code/compare.R result inputs

The first two commands need no answers. The last two need the two files of answers, whose layout is in `improved/README.md`.

## 9. Files
- `README.md`: where the original materials are, and how to run.
- `improved/`: `code/`, `inputs/` (the numbers printed in Table 4), `test/`, `out/` (choices, places searched, checks) and `README.md`.

The authors published no files, and the article is not copied here.
