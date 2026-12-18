WITH lap_pairs AS (
    SELECT
        l.session_id,
        l.entry_id,
        d.abbreviation AS driver_code,
        l.lap_number,
        l.stint,
        l.compound,
        l.tyre_life,
        l.lap_time,
        LEAD(l.lap_number) OVER driver_session AS next_lap_number,
        LEAD(l.stint) OVER driver_session AS next_stint,
        LEAD(l.lap_time) OVER driver_session AS next_lap_time
    FROM clean_race_laps AS l
    JOIN entries AS e ON l.entry_id = e.entry_id
    JOIN drivers AS d ON e.driver_id = d.id
    WINDOW driver_session AS (
        PARTITION BY l.session_id, l.entry_id
        ORDER BY l.lap_number
    )
)
SELECT lap_pairs.*, events.event_id, events.season, events.event_name, events.date AS event_date
FROM lap_pairs
JOIN sessions ON lap_pairs.session_id = sessions.session_id
JOIN events ON sessions.event_id = events.event_id
WHERE next_lap_number = lap_number + 1
  AND next_stint = stint;