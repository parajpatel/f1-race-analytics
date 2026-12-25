-- Everything the race predictor is allowed to know BEFORE lights out.
-- The window frames stop at "1 PRECEDING" so a race never sees its own result.
WITH base AS (
    SELECT
        r.race_id, r.season, r.round, r.date,
        re.driver_id, re.constructor_id, re.finish, re.points, re.status,
        COALESCE(re.grid, COUNT(*) OVER (PARTITION BY r.race_id)) AS grid,  -- pit lane = last
        re.grid IS NULL                                           AS pit_lane,
        COALESCE(re.finish, COUNT(*) OVER (PARTITION BY r.race_id)) AS result,  -- DNF = last
        COALESCE(q.q3, q.q2, q.q1)                                AS best_lap,
        MIN(COALESCE(q.q3, q.q2, q.q1)) OVER (PARTITION BY r.race_id) AS pole_lap
    FROM results re
    JOIN races r USING (race_id)
    LEFT JOIN qualifying q USING (race_id, driver_id)
    WHERE re.status NOT IN ('DNS', 'DNP')
),
team_race AS (                      -- one row per team per race
    SELECT race_id, date, constructor_id, AVG(result) AS team_result
    FROM base
    GROUP BY race_id, constructor_id
),
team_form AS (
    SELECT race_id, constructor_id,
        AVG(team_result) OVER (
            PARTITION BY constructor_id ORDER BY date
            ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING) AS team_form
    FROM team_race
)
SELECT
    b.race_id, b.season, b.round, b.driver_id, b.constructor_id,
    b.finish, b.status, b.result, b.grid, b.pit_lane,
    100.0 * (b.best_lap - b.pole_lap) / b.pole_lap   AS quali_gap_pct,
    AVG(b.result) OVER (
        PARTITION BY b.driver_id ORDER BY b.date
        ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING)    AS driver_form,
    t.team_form
FROM base b
JOIN team_form t USING (race_id, constructor_id)
ORDER BY b.date, b.grid;
