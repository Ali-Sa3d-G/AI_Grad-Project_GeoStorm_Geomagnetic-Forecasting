# Extended OMNIWeb download (decision D1) - step by step

I cannot reach OMNIWeb from my environment, so this is a manual step for you. [Verify] every menu name against the live form,
because I could not see it.

1. Open https://omniweb.gsfc.nasa.gov/form/dx1.html (the form the paper cites).
2. Choose the hourly OMNI2 data set (same as 24.txt, "OMNI2 ... 1 hour").
3. Date range: 2008-01-04 to the latest complete day available (aim for 2025-12-31 if present).
4. Select the same nine variables in the same order as 24.txt: Scalar B, BZ GSM, plasma temperature, proton density, plasma speed, flow pressure, electric field, Dst, F10.7 - then ADD Kp (and Ap).
5. Output: listing (text), not plot.
6. Save as `data/raw/omni_2008_2025_hourly.txt`. Do not edit it.
7. Write in `data/raw/manifest.json`: download date, form settings, the "Last Update" line from the file footer.
8. Make a second download for 2020-2025 in DAILY resolution if the form offers it (for the A3 check in the replication checklist).
9. Upload the file here. I will add the parser (the Kp x 10 scaling and Kp/Ap fill codes must be confirmed from the file and documentation, not guessed).

Also record: Dst for recent years may be provisional rather than final [Verify] - keep the download date.
