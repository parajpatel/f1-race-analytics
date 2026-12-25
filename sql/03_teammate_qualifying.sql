-- Who beat their teammate in qualifying in the latest season?
-- Same car, same day, so this is the cleanest driver comparison F1 has.
-- Compares the two in the last session where BOTH set a time (Q3, else Q2, else Q1).
WITH pairs AS (
    SELECT
        a.constructor_id,
        a.driver_id AS driver_a,
        b.driver_id AS driver_b,
        CASE
            WHEN a.q3 IS NOT NULL AND b.q3 IS NOT NULL THEN 100 * (b.q3 - a.q3) / a.q3
            WHEN a.q2 IS NOT NULL AND b.q2 IS NOT NULL THEN 100 * (b.q2 - a.q2) / a.q2
            WHEN a.q1 IS NOT NULL AND b.q1 IS NOT NULL THEN 100 * (b.q1 - a.q1) / a.q1
        END AS gap_pct              -- positive = driver_a was faster
    FROM qualifying a
    JOIN qualifying b
      ON  b.race_id = a.race_id
      AND b.constructor_id = a.constructor_id
      AND b.driver_id <> a.driver_id
    JOIN races r ON r.race_id = a.race_id
    WHERE r.season = (SELECT MAX(season) FROM races)
),
ranked AS (                         -- SQLite has no MEDIAN(), so rank the gaps
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY driver_a, driver_b, constructor_id ORDER BY gap_pct) AS rn,
        COUNT(*)     OVER (PARTITION BY driver_a, driver_b, constructor_id)                  AS n
    FROM pairs
    WHERE gap_pct IS NOT NULL
)
SELECT
    co.name                     AS team,
    da.name                     AS driver,
    db.name                     AS teammate,
    SUM(gap_pct > 0)            AS sessions_won,
    SUM(gap_pct < 0)            AS sessions_lost,
    ROUND(AVG(CASE WHEN rn IN ((n + 1) / 2, (n + 2) / 2) THEN gap_pct END), 3) AS median_gap_pct
FROM ranked
JOIN drivers da      ON da.driver_id = driver_a
JOIN drivers db      ON db.driver_id = driver_b
JOIN constructors co USING (constructor_id)
GROUP BY constructor_id, driver_a, driver_b
HAVING COUNT(*) >= 5 AND median_gap_pct > 0
ORDER BY median_gap_pct DESC;
