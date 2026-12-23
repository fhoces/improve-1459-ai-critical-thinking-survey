# For a holder of the answers: the output of run.R against the printed Table 4.
# Usage: Rscript code/compare.R <output folder of run.R> <folder with printed_table4.csv and printed_table4_header.csv>
a <- commandArgs(TRUE); rd <- function(d, f) read.csv(file.path(d, f))
o <- rd(a[1], "table4_cells.csv"); h <- rd(a[1], "table4_header.csv"); p <- rd(a[2], "printed_table4.csv"); q <- rd(a[2], "printed_table4_header.csv")
m <- merge(p, o, by = c("term", "model"), suffixes = c("_printed", "")); if (nrow(m) != 98) stop("98 cells expected")
k <- merge(q, h, by = "model", suffixes = c("_printed", "")); if (nrow(k) != 7) stop("7 models expected")
x <- m[m$term == "conf_ai" & m$model == "enaction", ]
ok <- abs(x$estimate / x$estimate_printed - 1) <= .04
m$agrees <- abs(m$estimate - m$estimate_printed) <= .005 + 1e-9
m$p_agrees <- ifelse(m$p_sign == "<", m$p_corrected < .001, abs(m$p_corrected - m$p_printed) <= .0005 + 1e-9)
k$agrees <- k$n == k$n_printed & k$distribution == k$distribution_printed
k$r2_agrees <- abs(k$r2_conditional - k$r2) <= .005 + 1e-9
out <- c(paste0("Main output (confidence in AI, critical thinking), within 4 percent of the printed value: ", if (ok) "yes" else "NO"),
  paste0("N and distribution of the answers, models that agree: ", sum(k$agrees), " of 7", if (!all(k$agrees)) paste0(" (not: ", paste(k$model[!k$agrees], collapse = ", "), ")")),
  paste0("Conditional R squared at the printed digits: ", sum(k$r2_agrees), " of 7"),
  paste0("Coefficients at the printed digits: ", sum(m$agrees), " of 98"), paste0("Corrected p-values at the printed digits: ", sum(m$p_agrees), " of 98"),
  if (any(!m$agrees)) paste0("Coefficients that differ: ", paste(m$model[!m$agrees], m$term[!m$agrees], collapse = ", ")))
writeLines(out, file.path(a[1], "comparison.txt")); cat(out, sep = "\n")
