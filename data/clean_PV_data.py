import pandas as pd
import matplotlib.pyplot as plt

pv = pd.read_csv("PV_data_raw.csv", index_col=0, parse_dates=True, skiprows=10, usecols=["time", "P"])
#delete the last 9 rows that do not contain numbers
pv = pv[:-9]
#convert index to datetime
pv.index = pd.to_datetime(pv.index, format="%Y%m%d:%H%M")

#Select the day
years = pv.index.year.unique()

#Select the day for each year
# pv_data = pd.DataFrame(({year: pv.loc[f"{year}-10-08"]["P"].tolist()} for year in years))

pv1 = pv.loc["2005-10-08"]
pv2 = pv.loc["2006-10-08"]
pv3 = pv.loc["2007-10-08"]
pv4 = pv.loc["2008-10-08"]
pv5 = pv.loc["2009-10-08"]
pv6 = pv.loc["2010-10-08"]
pv7 = pv.loc["2011-10-08"]
pv8 = pv.loc["2012-10-08"]
pv9 = pv.loc["2013-10-08"]
pv10 = pv.loc["2014-10-08"]
pv11 = pv.loc["2015-10-08"]
pv12 = pv.loc["2016-10-08"]
pv13 = pv.loc["2017-10-08"]
pv14 = pv.loc["2018-10-08"]
pv15 = pv.loc["2019-10-08"]
pv16 = pv.loc["2020-10-08"]

#Save the data in a dataframe
pv_data = pd.DataFrame({"2005": pv1["P"].tolist(),
                        "2006": pv2["P"].tolist(),
                        "2007": pv3["P"].tolist(),
                        "2008": pv4["P"].tolist(),
                        "2009": pv5["P"].tolist(),
                        "2010": pv6["P"].tolist(),
                        "2011": pv7["P"].tolist(),
                        "2012": pv8["P"].tolist(),
                        "2013": pv9["P"].tolist(),})

#visualize the data
pv_data.plot()

#2012 is the year with the highest PV production for the chosen day
#Normalize the production
pv8["P"] = pv8["P"]/max(pv8["P"])
#export the data
pv8.to_csv("PV_data_10_08.csv", index=True, header=True)