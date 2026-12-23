# The seven regressions of Table 4: random intercept per respondent, lme4 (PDF page 6).
suppressPackageStartupMessages(library(lme4))
TERMS <- c("task_advice", "task_information", "conf_self", "conf_ai", "conf_eval", "gender_woman", "gender_nonbinary",
           "age_18_24", "age_35_44", "age_45_54", "age_55", "risk_high", "reflect_z", "trust_z")
MODELS <- c("enaction", "knowledge", "comprehension", "application", "analysis", "synthesis", "evaluation")

fit_one <- function(D, y, sw, terms = TERMS, reml = sw$linear == "reml") {
  f <- as.formula(paste(y, "~", paste(terms, collapse = " + "), "+ (1 | participant_id)"))
  if (y == "enaction") glmer(f, D, family = binomial, nAGQ = sw$nagq, control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
  else lmer(f, D, REML = reml, control = lmerControl(optimizer = "bobyqa"))
}
r2 <- function(m) {                                   # Nakagawa and Schielzeth: marginal and conditional
  vf <- var(as.vector(model.matrix(m) %*% fixef(m))); vu <- as.numeric(VarCorr(m)[[1]])
  ve <- if (isGLMM(m)) pi^2 / 3 else sigma(m)^2
  c(marginal = vf / (vf + vu + ve), conditional = (vf + vu) / (vf + vu + ve)) }

run_models <- function(D, sw) {
  cells <- list(); head <- list()
  for (y in MODELS) {
    d <- D[!is.na(D[[y]]), ]; warn <- character()
    m <- withCallingHandlers(fit_one(d, y, sw), warning = function(w) { warn <<- c(warn, conditionMessage(w)); invokeRestart("muffleWarning") })
    warn <- c(warn, unlist(m@optinfo$conv$lme4$messages))
    b <- fixef(m)
    if (length(b) != length(TERMS) + 1) stop(y, ": a term has no variation and was dropped: ", paste(setdiff(TERMS, names(b)), collapse = ", "))
    se <- sqrt(diag(as.matrix(vcov(m))))
    p <- 2 * pnorm(-abs(b / se))[TERMS]
    if (sw$p == "lrt") { full <- logLik(fit_one(d, y, sw, reml = FALSE))
      p <- sapply(TERMS, function(t) pchisq(2 * as.numeric(full - logLik(fit_one(d, y, sw, setdiff(TERMS, t), reml = FALSE))), 1, lower.tail = FALSE)) }
    cells[[y]] <- data.frame(term = TERMS, model = y, estimate = b[TERMS], se = se[match(TERMS, names(b))], p_raw = p, row.names = NULL)
    v <- table(factor(d[[y]], if (y == "enaction") 1:0 else -2:2)); r <- r2(m)
    head[[y]] <- data.frame(model = y, n = nrow(d), respondents = length(unique(d$participant_id)), distribution = paste(v, collapse = "/"),
                            r2_marginal = r[[1]], r2_conditional = r[[2]], sd_intercept = sqrt(as.numeric(VarCorr(m)[[1]])),
                            messages = if (length(warn)) paste(unique(warn), collapse = " | ") else "none")
  }
  cells <- do.call(rbind, cells)
  if (nrow(cells) != 98) stop("98 terms expected")
  cells$p_corrected <- p.adjust(cells$p_raw, "BH")    # over the 98 terms together
  cells$stars <- as.character(cut(cells$p_corrected, c(-1, .001, .01, .05, 2), c("***", "**", "*", ""), right = FALSE))
  list(cells = cells, head = do.call(rbind, head))
}
