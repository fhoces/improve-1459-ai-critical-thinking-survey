# Usage: Rscript code/run.R <participants.csv> <examples.csv> <output folder> [switch=value ...]
# Switches (first value = default):  trust_d=reversed|as_is   z_over=respondents|examples   nagq=1|2 to 25   linear=reml|ml   p=wald|lrt
SW <- list(trust_d = c("reversed", "as_is"), z_over = c("respondents", "examples"), nagq = 1:25, linear = c("reml", "ml"), p = c("wald", "lrt"))
here <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1]))
a <- commandArgs(TRUE); if (length(a) < 3) stop("three arguments are needed: participants, examples, output folder")
sw <- lapply(SW, `[`, 1)
for (s in a[-(1:3)]) { kv <- strsplit(s, "=", fixed = TRUE)[[1]]
  if (length(kv) != 2 || !(kv[1] %in% names(SW)) || !(kv[2] %in% as.character(SW[[kv[1]]]))) stop("switch not known: ", s)
  sw[[kv[1]]] <- if (kv[1] == "nagq") as.integer(kv[2]) else kv[2] }
source(file.path(here, "prepare.R")); source(file.path(here, "models.R"))
dir.create(a[3], showWarnings = FALSE, recursive = TRUE)
pr <- prepare(a[1], a[2], sw); r <- run_models(pr$data, sw)
w <- function(d, f) write.csv(d, file.path(a[3], f), row.names = FALSE)
w(pr$counts, "counts.csv"); w(r$cells, "table4_cells.csv"); w(r$head, "table4_header.csv")
writeLines(paste(names(sw), unlist(sw), sep = "="), file.path(a[3], "switches.txt"))
T4 <- sapply(MODELS, function(m) { c <- r$cells[r$cells$model == m, ]
  sprintf("%.2f%s (p %s)", c$estimate, c$stars, ifelse(c$p_corrected < .001, "< 0.001", sprintf("= %.3f", c$p_corrected))) })
w(data.frame(term = TERMS, T4), "table4.csv")
if (any(r$head$messages != "none")) message("lme4 left messages: see table4_header.csv")
