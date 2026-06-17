import pandas as pd
import numpy as np
import os

def get_csv():
    file_path = os.path.join("rasexamples", "unaltered.CSV")
    df = pd.read_csv(file_path)
    return df

#will not touch the unaltered csv, will create a new csv saved to project root

#New column 'flight event' which is the new first column, appended to the left of the dataframe, with the following values:
#contains ignition at the ignition time row
#contains off-rail at the off-rail time row
#contains max-q when max-q is reached, Max Q = 0.5*(air density)*(velocity in m/s)^2
#contains burnout when burnout is reached
#contains apogee when apogee is reached
#contains drogue deployment time
#contains theoretical main time

#5 new columns appended to the right of the dataframe, with the following values:
#new column Altitude (m), obtained by multiplying Altitude (ft) by 0.3048

#new column Temp NASA
#new column P NASA
#new column Rho NASA
#obtained from this website: http://grc.nasa.gov/www/k-12/airplane/atmosmet.html