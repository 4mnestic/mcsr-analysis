-- Helpers used by the analysis queries.

-- Half-width of a 95% confidence interval for a proportion.
create macro ci95(p, n) as 1.96 * sqrt(p * (1 - p) / n);
