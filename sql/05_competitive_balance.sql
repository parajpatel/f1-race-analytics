-- How concentrated is F1? Treat it like a market.
-- HHI = sum of squared market shares, the index antitrust regulators use.
-- 10,000 would mean one team took every point.
WITH team_points AS (
    SELECT r.season, re.constructor_id, SUM(re.points) AS points
    FROM results re
    JOIN races r USING (race_id)
    GROUP BY r.season, re.constructor_id
),
shares AS (
    SELECT *,
        100.0 * points / SUM(points) OVER (PARTITION BY season)          AS share,
        ROW_NUMBER() OVER (PARTITION BY season ORDER BY points DESC)     AS place
    FROM team_points
)
SELECT
    season,
    ROUND(SUM(share * share))                              AS hhi,
    MAX(CASE WHEN place = 1 THEN co.name END)              AS top_team,
    ROUND(MAX(share), 1)                                   AS top_team_share_pct,
    ROUND(SUM(CASE WHEN place <= 3 THEN share END), 1)     AS top3_share_pct
FROM shares
JOIN constructors co USING (constructor_id)
GROUP BY season
ORDER BY season;
