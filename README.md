# DataForge
Aggregation tool for RasAero and OpenRocket outputs

Create and start your python venv, choose depending on which terminal you are using:

## Cmd
```
python -m venv venv
venv\Scripts\Activate.ps1 # cmd 
```

## Powershell
```
python -m venv venv 
venv\Scripts\Activate.ps1
```
then install the requirements from the requirements.txt: 
```
pip install -r requirements.txt
```

# Features:
## RasAero

Place your raw RasAero output CSV into the folder RasAero-raw, and rename the CSV to 'unaltered'. Run the RasAgrr script and the output CSV will be generated
- Currently present flight events
    - Max Q
    - Apogee
    - Drogue
    - Ignition
    - Burnout
    - Off rail

## OpenRocket
- Can obtain xyz from OpenRocket output CSV's

## Average of both tools
- Can create average CSV from both tools
