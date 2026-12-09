# Data

Large files are git-ignored; regenerate with the commands below.

## JPL DE441 excerpts (1–2510 CE)
Cut directly from NAIF over HTTP (no 3 GB download):
```powershell
$u="https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets"
.\.venv\Scripts\python.exe -m jplephem excerpt --targets 1,2,3,4,5,6,10,301,399 0001/01/01 0491/01/01 "$u/de441_part-1.bsp" data\de441_0001_0490.bsp
.\.venv\Scripts\python.exe -m jplephem excerpt --targets 1,2,3,4,5,6,10,301,399 0490/01/01 1969/07/15 "$u/de441_part-1.bsp" data\de441_0490_1969.bsp
.\.venv\Scripts\python.exe -m jplephem excerpt --targets 1,2,3,4,5,6,10,301,399 1969/07/01 2510/01/01 "$u/de441_part-2.bsp" data\de441_1969_2510.bsp
```
Reference: Park et al. (2021), AJ 161:105. DE441 is JPL's recommended ephemeris for historical work.

## NASA Five Millennium Canon of Lunar Eclipses (Espenak & Meeus)
`5MKLEcatalog.txt` — fixed-width ASCII from https://www.eclipsewise.com/lunar/LEpubs/5MKLEcatalog.txt
(−1999 to +3000; times in TD; dates before 1582-10-15 Julian).
