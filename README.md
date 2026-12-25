# Wave forecast relay

Every 3 hours a GitHub Action saves CDIP MOP nearshore forecasts for four San Diego points to waves.json.

Data: Coastal Data Information Program (CDIP), Scripps Institution of Oceanography. https://cdip.ucsd.edu

history/ holds hourly conditions per spot, one CSV a month: CDIP wave height and period, Open-Meteo
swell direction and wind (CC BY 4.0, https://open-meteo.com), NOAA CO-OPS tide prediction. These are
model values and predictions, not measurements.
