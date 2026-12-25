-- Who finishes better than their starting spot says they should?
-- Raw "places gained" flatters people who start at the back (nowhere to go but up),
-- so first work out the average finish for each grid slot, then compare to that.
WITH classified AS (
    SELECT driver_id, grid, finish
    FROM results
    WHERE grid IS NOT NULL AND finish IS NOT NULL
),
expected AS (
    SELECT grid, AVG(finish) AS expected_finish
    FROM classified
    GROUP BY grid
)
SELECT
    d.name                                          AS driver,
    COUNT(*)                                        AS races,
    ROUND(AVG(c.grid), 1)                           AS avg_grid,
    ROUND(AVG(c.finish), 1)                         AS avg_finish,
    ROUND(AVG(e.expected_finish - c.finish), 2)     AS places_better_than_expected
FROM classified c
JOIN expected e USING (grid)
JOIN drivers d  USING (driver_id)
GROUP BY c.driver_id
HAVING COUNT(*) >= 50
ORDER BY places_better_than_expected DESC;
