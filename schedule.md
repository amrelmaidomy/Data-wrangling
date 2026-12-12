# Annual refresh

On 2 January at 06:00 Africa/Cairo, run in a new release directory with empty raw storage and CONTACT_EMAIL exported by the scheduler. Set the three years first.

    0 6 2 1 * cd /srv/calendar/staging && .venv/bin/python src/pipeline.py --download

Four attempts per resource with exponential waits starting at 1.05 seconds and a 35-second timeout. On failure inspect logs/pipeline.log, correct the cause and resume from cache. Keep the prior release until all checks and alias reviews pass. Archive the complete new directory including hashes.
