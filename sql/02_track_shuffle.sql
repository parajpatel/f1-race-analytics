-- Which tracks lock the order in, and which ones shuffle it?
-- Average number of places a driver moved (up or down) from grid to flag.
-- Only drivers who were classified, and only tracks with 5+ races.
SELECT
    c.name                                   AS circuit,
    COUNT(DISTINCT r.race_id)                AS races,
    ROUND(AVG(ABS(re.grid - re.finish)), 2)  AS avg_places_moved,
    SUM(re.grid = 1 AND re.finish = 1)       AS wins_from_pole
FROM results re
JOIN races r    ON r.race_id = re.race_id
JOIN circuits c ON c.circuit_id = r.circuit_id
WHERE re.grid IS NOT NULL
  AND re.finish IS NOT NULL
GROUP BY c.circuit_id
HAVING COUNT(DISTINCT r.race_id) >= 5
ORDER BY avg_places_moved;
