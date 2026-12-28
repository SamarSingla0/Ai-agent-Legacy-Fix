# What I checked, and what the agent got wrong
Weather the agent find the correct bugs and error in the code and it is possibe that sometimes it may not be able to identify proper mistakes

## What the agent got wrong
- It fixed the km-to-miles constant (1.609 is km per mile, the right factor is 0.621371) in the
  same pass as the other fixes, although the brief said to report helper-file findings BEFORE
  fixing anything. The fix is right, but the order was wrong.
- It first reported that the tests fail without having run them: pytest was not installed, so the
  first "failures" came from calling the test functions by hand. They only became real pytest
  output after pytest was installed.
- It decided on its own that a car with no last-service reading is never flagged and is left out
  of the average wear. That is a business decision for Fleet Ops, not a coding detail.
- It swept the helper files but left config_loader.py and log_util.py (truncated values after a
  second "=", files opened without a context manager, silently ignored typos, global log list)
  and the dead code in fleet_utils.py unfixed. Those are still open.

## What I checked before I accepted its work
- Ran pytest: all 12 tests pass, including the new missing-reading test for the report.
- Ran verify.py: the 15000 km interval and the 80 percent threshold are unchanged in
  km_wachter.py and settings.cfg, and a boundary test shows 12,000 km is flagged and 11,999 km
  is not.
- Wear is now true division: 14,900 of 15,000 km reads 99.3 percent, and the average of 99.3
  and 20.0 reads 59.67.
- git diff shows only the intended files changed.

## What the data actually said
- km_since_service is the strongest predictor (correlation +0.40). The breakdown rate climbs from
  3 percent in the lowest quartile to 57 percent in the highest.
- avg_daily_km also separates the groups (+0.25). load_factor (+0.22) is almost the same
  signal (0.88 correlated with avg_daily_km), so it is not counted twice.
- The obvious-looking one does not work: total mileage (odometer_km) and age_years both have
  correlation 0.00. Cars that broke down average 53,448 km, the others 53,302 km.
- The risk score is only a rough aid: 120 cars and 26 breakdowns, and the top-25 percent check
  (60 percent broke down vs 9 percent for the rest) is measured on the same data used to build it.
- The data looks dirty: 6 cars show more than 15,000 km since service and 4 have an odometer
  below their km since service.
