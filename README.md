# Improvement of "The Impact of Generative AI on Critical Thinking: Self-Reported Reductions in Cognitive Effort and Confidence Effects From a Survey of Knowledge Workers" (Lee, Sarkar, Tankelevitch, Drosos, Rintel, Banks and Wilson)

CHI '25, 2025, https://doi.org/10.1145/3706598.3713778.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: R code, written from the paper by the
census project, that goes from the answers to the printed questionnaire to the seven regressions of Table 4. It also checks the paper's printed
numbers against each other. **The code has never run on the survey's answers, which are not published.** Everything is in `improved/`. It holds none
of the authors' files and no survey answers. The numbers of Table 4 are typed in `improved/inputs/` as targets.

## Where to get the original materials

- **The paper** (CC BY 4.0): https://doi.org/10.1145/3706598.3713778. The questionnaire is its Appendix A.1. The authors published no code and no
  data that we could find. Section 2 of the report lists the places searched.
- **The answers of the 319 respondents**: held by the authors. The paper does not say whether they can be shared. The first author's address is on
  the first page of the paper.

## Running

R 4.4.0 with lme4 1.1-35.3, and Python 3 with numpy, pandas, scipy and statsmodels for the tests. From `improved/`:

    Rscript code/printed_checks.R      # the paper's printed numbers against each other
    python3 test/run_tests.py          # made-up files, about three minutes

The two commands for a holder of the answers, and the layout of the input files, are in `improved/README.md`.
