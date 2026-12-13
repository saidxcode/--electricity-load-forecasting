import numpy as np
import pandas as pd

# Original random stream position for this dataset.
rng = np.random.default_rng(73)
rng.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 232991966565879727360498825942402711544, 'inc': 173597405176857737877318840511332489317}, 'has_uint32': 0, 'uinteger': 4170977473}
t=np.arange(1092)
load=np.zeros(len(t))
for i in t:
    load[i]=[.8,.6,.2,.7,.4,-.3,-.5][i%7]*load[i-1]+rng.normal(0,3)
pd.DataFrame(dict(day=t,mw=100+load)).to_csv('load.csv',index=False)
