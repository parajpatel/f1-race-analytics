-- How much does your starting spot matter?
-- For each grid slot: how often does it turn into a win, a podium, or points?
SELECT
    grid,
    COUNT(*)                                             AS starts,
    ROUND(100.0 * AVG(COALESCE(finish = 1, 0)), 1)       AS win_pct,
    ROUND(100.0 * AVG(COALESCE(finish <= 3, 0)), 1)      AS podium_pct,
    ROUND(100.0 * AVG(COALESCE(finish <= 10, 0)), 1)     AS top10_pct
FROM results
WHERE grid BETWEEN 1 AND 20
GROUP BY grid
ORDER BY grid;
