-- Classify every 2023-2025 Cup race into one of four track types.
CREATE OR REPLACE TABLE results AS
SELECT *,
  CASE
    WHEN Surface = 'road' THEN 'Road course'
    WHEN Track IN ('Daytona International Speedway','Talladega Superspeedway','Atlanta Motor Speedway')
      THEN 'Superspeedway (drafting)'
    WHEN Length < 1.0 THEN 'Short track (<1 mi)'
    ELSE 'Intermediate oval (1-2.5 mi)'
  END AS track_type,
  (Status <> 'running')::INT AS dnf
FROM read_csv_auto('data/cup_2023_2025.csv');
