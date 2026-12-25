CREATE VIEW intervals AS
SELECT t.*, submitted, posted,
 CAST(julianday(submitted)-julianday(completed) AS INTEGER) AS to_submit,
 CAST(julianday(posted)-julianday(submitted) AS INTEGER) AS to_post,
 CAST(julianday(posted)-julianday(completed) AS INTEGER) AS elapsed,
 CAST(julianday(coalesce(posted,cutoff))-julianday(completed) AS INTEGER) AS observed_days,
 posted IS NULL AS censored
FROM trials t LEFT JOIN events USING(nct);

CREATE VIEW detail AS
SELECT *,
 CASE WHEN elapsed BETWEEN 0 AND 365 THEN 1
      WHEN elapsed > 365 OR (censored AND observed_days >= 365) THEN 0 END AS timely,
 CASE WHEN to_submit >= 0 AND to_post >= 0 THEN 1 ELSE 0 END AS paired
FROM intervals;

CREATE VIEW summary AS
SELECT coalesce(sponsor,'ALL') AS class, count(*) AS studies,
 count(timely) AS denominator, sum(timely) AS within365,
 round(100.0*avg(timely),2) AS pct, sum(censored) AS unposted,
 sum(paired) AS pairs, median(CASE WHEN paired THEN to_submit END) AS submit_days,
 median(CASE WHEN paired THEN to_post END) AS posting_days
FROM (SELECT * FROM detail UNION ALL
 SELECT nct,NULL,completed,cutoff,submitted,posted,to_submit,to_post,elapsed,observed_days,censored,timely,paired FROM detail)
GROUP BY sponsor ORDER BY studies DESC;
