# Arithmetic on the numbers printed in the paper. No survey answers are needed.
# Usage: Rscript code/printed_checks.R      (from the folder that holds code/ and inputs/)
h <- read.csv("inputs/printed_table4_header.csv"); p <- read.csv("inputs/printed_table4.csv")
out <- character(); say <- function(...) out <<- c(out, paste0(...))
d <- lapply(strsplit(h$distribution, "/"), as.numeric); names(d) <- h$model
say("1. Reading of Table 4 (PDF page 10)")
say("   cells read: ", nrow(p), " (14 terms x 7 models)")
say("   counts of the answers sum to the printed N: ", paste(h$model, sapply(d, sum) == h$n, collapse = ", "))
st <- ifelse(p$p_sign == "<", "***", ifelse(p$p_printed < .01, "**", ifelse(p$p_printed < .05, "*", "")))
say("   stars agree with the printed p-values under * .05, ** .01, *** .001: ", sum(st == p$stars), " of ", nrow(p))
say("2. Cases")
say("   examples shared 319 x 3 = ", 319 * 3, "; less 11 and 11 removed = ", 957 - 22, "; the paper keeps 936 (PDF page 6). Off by one.")
say("   by task type 374 + 303 + 259 = ", 374 + 303 + 259)
say("   936 - 930 (N of the main model) = 6 = the 2 respondents with gender 'prefer not to say' (Table 3) x 3 examples.")
say("   Critical thinking reported: 555 of 936 in the text, 551 of 930 in Table 4: 4 yes and 2 no among the 6.")
say("3. Share of examples with less or much less effort (text, PDF page 12), from the counts of Table 4")
txt <- c(knowledge = 72, comprehension = 79, application = 69, analysis = 72, synthesis = 76, evaluation = 55)
for (m in names(txt)) { s <- 100 * sum(d[[m]][1:2]) / sum(d[[m]])
  say("   ", m, ": ", sprintf("%.1f", s), " against ", txt[[m]], if (round(s) == txt[[m]]) "  agrees" else "  DIFFERS") }
say("4. Benjamini-Hochberg over 98 tests (PDF pages 6 and 7)")
k <- sum(p$stars != ""); top <- max(p$p_printed[p$stars != ""])
say("   cells with a star: ", k, "; largest printed p-value among them: ", top)
lo <- (top - .0005) * k / 98; hi <- (top + .0005) * k / 98
say("   if the printed p-values are already corrected, the uncorrected one behind it is ", top, " x ", k, " / 98 = ",
    sprintf("%.4f", top * k / 98), " (", sprintf("%.4f", lo), " to ", sprintf("%.4f", hi), " given rounding); the paper prints a threshold of 0.007",
    if (round(top * k / 98, 3) == .007) "  agrees" else "  DIFFERS")
tb <- sort(table(p$p_printed[p$p_sign == "="]), decreasing = TRUE)
rep3 <- tb[tb >= 5]
say("   values that repeat five times or more, a mark of this correction: ", paste0(names(rep3), " (", rep3, " cells, ",
    sapply(names(rep3), function(v) length(unique(p$model[p$p_printed == as.numeric(v)]))), " models)", collapse = ", "))
say("   They repeat across models, so the correction was made over the seven models together.")
say("5. Base levels: 'the most common factor level' (PDF page 6)")
say("   task type Creation 374 of 936, gender Man 159 of 319, age 25-34 143 of 319: most common, agrees with Table 4")
hi4 <- 59 + 44 + 38 + 35
say("   occupation: four of the five high-risk groups named on PDF page 5 have 59 + 44 + 38 + 35 = ", hi4,
    " of 319 respondents in Table 3 (", sprintf("%.1f", 100 * hi4 / 319), " percent), before Sales and Related is added.")
say("   High is then the most common level, and Table 4 uses Low as the base. DIFFERS from the stated rule. The other coefficients do not depend on this.")
writeLines(out, "out/checks_printed.txt"); cat(out, sep = "\n")
