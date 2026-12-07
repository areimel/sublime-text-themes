-- Kestrel-7 station schema (sample for theme testing).
/* Block comment: sightings are append-only;
   thresholds live in a separate table. */
CREATE SCHEMA IF NOT EXISTS kestrel;

CREATE TABLE kestrel.receivers (
    receiver_id   SERIAL PRIMARY KEY,
    name          VARCHAR(64) NOT NULL UNIQUE,
    band          CHAR(3)     NOT NULL CHECK (band IN ('HF', 'VHF', 'UHF')),
    gain_db       NUMERIC(5, 2) DEFAULT 1.50,
    enabled       BOOLEAN     NOT NULL DEFAULT TRUE,
    installed_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE kestrel.sightings (
    sighting_id   BIGSERIAL PRIMARY KEY,
    receiver_id   INT NOT NULL REFERENCES kestrel.receivers (receiver_id),
    freq_mhz      DOUBLE PRECISION NOT NULL,
    power_dbm     REAL,
    note          TEXT DEFAULT 'it''s quiet',
    observed_at   TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_sightings_observed ON kestrel.sightings (observed_at DESC);

INSERT INTO kestrel.receivers (name, band, gain_db)
VALUES ('vhf-north', 'VHF', 1.5),
       ('uhf-array', 'UHF', -2.25),
       ('hf-dish', 'HF', NULL);

-- Ranked peaks for the last day. DEPRECATED: replaced by the v2 view.
WITH recent AS (
    SELECT s.receiver_id,
           s.power_dbm,
           s.observed_at
      FROM kestrel.sightings AS s
     WHERE s.observed_at >= now() - INTERVAL '24 hours'
       AND s.power_dbm IS NOT NULL
),
ranked AS (
    SELECT r.receiver_id,
           MAX(r.power_dbm)                AS peak_dbm,
           AVG(r.power_dbm)::NUMERIC(6, 2) AS mean_dbm,
           COUNT(*)                        AS hits
      FROM recent r
     GROUP BY r.receiver_id
    HAVING COUNT(*) > 0
)
SELECT rc.name,
       rk.peak_dbm,
       COALESCE(rk.mean_dbm, 0) AS mean_dbm,
       rk.hits,
       CASE WHEN rk.peak_dbm > -70 THEN 'hot' ELSE 'quiet' END AS status
  FROM ranked rk
  JOIN kestrel.receivers rc ON rc.receiver_id = rk.receiver_id
 WHERE rc.enabled = TRUE
   AND rc.name LIKE 'vhf-%'
 ORDER BY rk.peak_dbm DESC NULLS LAST
 LIMIT 10;

UPDATE kestrel.receivers
   SET enabled = FALSE, gain_db = gain_db - 0.5
 WHERE band = 'HF' AND installed_at < '2026-01-01'::DATE;

SELECT "name", 'literal' || CHR(9) || 'tab', 42, 3.14e2, -1.0
  FROM kestrel.receivers
 WHERE gain_db <> 0 OR gain_db IS NOT DISTINCT FROM NULL;
