--QUERY 8
BEGIN;
INSERT INTO circuits (name, country)
VALUES ('Example Circuit', 'Armenia');
INSERT INTO events (circuit_id, date, season, event_name)
SELECT circuit_id, '2026-10-25', '2026', 'Armenian Grand Prix'
FROM circuits WHERE name = 'Example Circuit';
INSERT INTO sessions (event_id, session_date, session_type)
SELECT event_id, '2026-10-25', 'R'
FROM events WHERE event_name = 'Armenian Grand Prix';
INSERT INTO weather (session_id, time_seconds, air_temp, wind_speed, wind_direction, rain, track_temp, humidity)
VALUES (last_insert_rowid(), 0, 22.0, 2.5, 180, 0, 31.0, 55);
INSERT INTO results (entry_id, session_id, finish_position, grid_position, points, status)
SELECT
    e.entry_id,
    s.session_id,
    1,
    1,
    25,
    'Finished'
FROM sessions s
JOIN events ev ON ev.event_id = s.event_id
JOIN drivers d ON d.abbreviation = 'VER'
JOIN entries e ON e.driver_id = d.id AND e.season = '2026'
WHERE ev.event_name = 'Armenian Grand Prix';

SELECT result_id, r.points, r.finish_position FROM results r
    JOIN entries e ON r.entry_id = e.entry_id
    JOIN drivers d ON e.driver_id = d.id
    JOIN sessions s ON r.session_id = s.session_id
    JOIN events ev ON s.event_id = ev.event_id
    WHERE d.abbreviation = 'VER' AND session_type = 'R' AND event_name = 'Armenian Grand Prix' AND ev.season = '2026';

--QUERY 9

UPDATE results
SET
    finish_position = 5,
    points = 10
WHERE result_id = (
    SELECT result_id FROM results r
    JOIN entries e ON r.entry_id = e.entry_id
    JOIN drivers d ON e.driver_id = d.id
    JOIN sessions s ON r.session_id = s.session_id
    JOIN events ev ON s.event_id = ev.event_id
    WHERE d.abbreviation = 'VER' AND session_type = 'R' AND event_name = 'Armenian Grand Prix' AND ev.season = '2026'
);

SELECT result_id, r.points, r.finish_position FROM results r
    JOIN entries e ON r.entry_id = e.entry_id
    JOIN drivers d ON e.driver_id = d.id
    JOIN sessions s ON r.session_id = s.session_id
    JOIN events ev ON s.event_id = ev.event_id
    WHERE d.abbreviation = 'VER' AND session_type = 'R' AND event_name = 'Armenian Grand Prix' AND ev.season = '2026';

--QUERY 10
DELETE FROM laps
WHERE lap_id NOT IN (
    SELECT MIN(lap_id) FROM laps GROUP BY entry_id, session_id, lap_number
);
ROLLBACK;

SELECT COUNT(event_name) FROM events WHERE event_name = 'Armenian Grand Prix';