# From the answers (two files, layout in README.md) to one row per example. Base R only.
# PDF pages in the comments are those of the CHI 2025 article.
RISK_HIGH <- c("g", "h", "o", "u", "v")          # page 5: Office, Sales, Arts, Computer, Business (letters of Appendix A.1.2, item 6)
TASK <- c(a = "creation", b = "creation", c = "creation", d = "information", e = "information", f = "information",
          g = "information", h = "advice", i = "advice", j = "advice")          # Table 1 against Appendix A.1.1, item 2
AGE <- c(a = "18_24", b = "25_34", c = "35_44", d = "45_54", e = "55", f = NA)
GENDER <- c(a = "man", b = "woman", c = "nonbinary", d = NA)
EFFORT <- c(a = "knowledge", b = "comprehension", c = "application", d = "analysis", e = "synthesis", f = "evaluation")

read_input <- function(file, cols) {
  first <- readLines(file, n = 1, warn = FALSE)
  d <- read.csv(file, skip = if (startsWith(first, "MADE UP")) 1 else 0, colClasses = "character", na.strings = c("", "NA"))
  miss <- setdiff(cols, names(d)); if (length(miss)) stop(file, ": columns missing: ", paste(miss, collapse = ", "))
  d[cols]
}
one_of <- function(x, ok, what, na = FALSE) {
  bad <- if (na) !is.na(x) & !(x %in% ok) else !(x %in% ok)
  if (any(bad)) stop(what, ": value not allowed or missing: ", paste(unique(x[bad]), collapse = ", ")); x }
z <- function(x) (x - mean(x)) / sd(x)

prepare <- function(pfile, efile, sw) {
  P <- read_input(pfile, c("participant_id", "low_quality", "age", "gender", "occupation", "occupation_hand",
                           paste0("reflect_", letters[1:4]), paste0("trust_", letters[1:6])))
  E <- read_input(efile, c("participant_id", "example", "insufficient_detail", "duplicate_or_not_genai", "task_option", "task_type_hand",
                           paste0("effort_", letters[1:6]), "critical_thinking", "conf_self", "conf_ai", "conf_eval"))
  if (anyDuplicated(P$participant_id)) stop("participants: an id appears twice")
  if (anyDuplicated(E[c("participant_id", "example")])) stop("examples: an example appears twice")
  if (length(setdiff(E$participant_id, P$participant_id))) stop("examples: an id is not in the participants file")
  one_of(P$low_quality, c("0", "1"), "low_quality"); one_of(E$insufficient_detail, c("0", "1"), "insufficient_detail")
  one_of(E$duplicate_or_not_genai, c("0", "1"), "duplicate_or_not_genai")
  n <- list(); count <- function(what, value, printed) n[[length(n) + 1]] <<- data.frame(what, value, printed)
  count("responses received", nrow(P), 333)
  P <- P[P$low_quality == "0", ]; E <- E[E$participant_id %in% P$participant_id, ]             # page 5
  count("respondents kept", nrow(P), 319); count("examples shared", nrow(E), 957)
  count("removed: insufficient detail", sum(E$insufficient_detail == "1"), 11)                  # page 6
  count("removed: duplicated or not generative AI", sum(E$duplicate_or_not_genai == "1"), 11)
  E <- E[E$insufficient_detail == "0" & E$duplicate_or_not_genai == "0", ]
  count("examples kept", nrow(E), 936)
  # respondents
  scale5 <- as.character(1:5)
  R <- sapply(P[paste0("reflect_", letters[1:4])], function(x) as.numeric(one_of(x, scale5, "reflect")))
  Tr <- sapply(P[paste0("trust_", letters[1:6])], function(x) as.numeric(one_of(x, scale5, "trust")))
  if (sw$trust_d == "reversed") Tr[, "trust_d"] <- 6 - Tr[, "trust_d"]                          # item (d) is worded against trust
  P$reflect <- rowMeans(R); P$trust <- rowMeans(Tr)
  P$gender <- unname(GENDER[one_of(P$gender, names(GENDER), "gender")]); P$age <- unname(AGE[one_of(P$age, names(AGE), "age")])
  one_of(P$occupation, letters[1:24], "occupation"); one_of(P$occupation_hand, c("high", "low"), "occupation_hand", na = TRUE)
  if (any(P$occupation != "x" & !is.na(P$occupation_hand))) stop("occupation_hand is only for occupation x (Other)")
  P$risk <- ifelse(P$occupation %in% RISK_HIGH, "high", "low")
  P$risk <- ifelse(P$occupation == "x" & !is.na(P$occupation_hand), P$occupation_hand, P$risk)
  count("occupation 'Other' with no hand code, taken as low risk", sum(P$occupation == "x" & is.na(P$occupation_hand)), NA)
  # examples
  one_of(E$task_option, letters[1:11], "task_option"); one_of(E$task_type_hand, unique(TASK), "task_type_hand", na = TRUE)
  E$task <- unname(TASK[E$task_option]); k <- E$task_option == "k"; h <- !is.na(E$task_type_hand)
  count("examples whose hand-coded type differs from the option picked", sum(h & !k & E$task != E$task_type_hand), NA)
  E$task[h] <- E$task_type_hand[h]                                                              # pages 4 and 5: the authors classified each example
  if (anyNA(E$task)) stop("task_option k (Other) needs task_type_hand: creation, information or advice")
  for (t in c("creation", "information", "advice")) count(paste("examples:", t), sum(E$task == t), c(creation = 374, information = 303, advice = 259)[[t]])
  E$enaction <- as.numeric(one_of(E$critical_thinking, c("yes", "no"), "critical_thinking") == "yes")
  count("examples with critical thinking", sum(E$enaction), 555)
  for (v in c("conf_self", "conf_ai", "conf_eval")) E[[v]] <- as.numeric(one_of(E[[v]], scale5, v))
  for (l in letters[1:6]) E[[EFFORT[[l]]]] <- as.numeric(one_of(E[[paste0("effort_", l)]], scale5, "effort", na = TRUE)) - 3     # page 5: -2 to +2, empty = N/A
  D <- merge(E, P[c("participant_id", "gender", "age", "risk", "reflect", "trust")], by = "participant_id")
  if (nrow(D) != nrow(E)) stop("rows lost in the merge")
  if (sw$z_over == "respondents") { D$reflect_z <- (D$reflect - mean(P$reflect)) / sd(P$reflect); D$trust_z <- (D$trust - mean(P$trust)) / sd(P$trust)
  } else { D$reflect_z <- z(D$reflect); D$trust_z <- z(D$trust) }
  drop <- is.na(D$gender) | is.na(D$age)                                                        # 936 to 930, see out/checks_printed.txt
  count("examples dropped: gender or age 'prefer not to say'", sum(drop), 6)
  D <- D[!drop, ]; count("examples in the main model", nrow(D), 930)
  dum <- function(x, l) as.numeric(x == l)                                                      # base levels as in Table 4
  D$task_advice <- dum(D$task, "advice"); D$task_information <- dum(D$task, "information")
  D$gender_woman <- dum(D$gender, "woman"); D$gender_nonbinary <- dum(D$gender, "nonbinary")
  for (a in c("18_24", "35_44", "45_54", "55")) D[[paste0("age_", a)]] <- dum(D$age, a)
  D$risk_high <- dum(D$risk, "high")
  list(data = D, counts = do.call(rbind, n))
}
