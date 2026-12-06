import os
txt = open(f"{os.getcwd()}/I1.txt").read().splitlines()

import pandas as pd

df = pd.DataFrame({"num": [int(x) for x in txt]})
df.dropna(inplace = True)
print(df.apply(lambda x: pd.Series(x.value_counts().index[:3]).product())) # part 1
print(df.apply(lambda x: pd.Series(x.value_counts().index[-3:]).product())) # part 2