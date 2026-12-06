-- 1. How strongly does starting spot predict finishing spot? (rank correlation per race, then averaged)
CREATE OR REPLACE TABLE race_corr AS
SELECT Season, Race, track_type, corr(start_rank, finish_rank) AS spearman
FROM (
  SELECT Season, Race, track_type,
         rank() OVER (PARTITION BY Season, Race ORDER BY Start)  AS start_rank,
         rank() OVER (PARTITION BY Season, Race ORDER BY Finish) AS finish_rank
  FROM results)
GROUP BY ALL;

-- 2. Summary by track type
CREATE OR REPLACE TABLE summary AS
SELECT r.track_type,
       count(DISTINCT (r.Season, r.Race))                              AS races,
       round(avg(c.spearman), 2)                                       AS avg_start_finish_corr,
       round(100.0 * sum(r.Win * (r.Start <= 10)::INT) / sum(r.Win), 0) AS pct_wins_from_top10_start,
       round(100.0 * sum(r.Win * (r.Start = 1)::INT)  / sum(r.Win), 0) AS pct_wins_from_pole,
       round(avg(CASE WHEN r.Start <= 5  THEN r.Finish END), 1)       AS avg_finish_top5_starters,
       round(avg(CASE WHEN r.Start >= 21 THEN r.Finish END), 1)       AS avg_finish_21plus_starters,
       round(100.0 * avg(r.dnf), 1)                                   AS dnf_rate_pct,
       round(avg(abs(r.Start - r.Finish)), 1)                         AS avg_positions_moved
FROM results r
JOIN (SELECT Season, Race, any_value(spearman) AS spearman FROM race_corr GROUP BY ALL) c
  USING (Season, Race)
GROUP BY r.track_type
ORDER BY avg_start_finish_corr DESC;
