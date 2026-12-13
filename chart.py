"""Regenerate the optional README figure with matplotlib."""
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('predictions.csv', index_col='date', parse_dates=True)
fig, (a,b) = plt.subplots(2, 1, figsize=(10,5), height_ratios=[2,1], layout='constrained')
fig.suptitle('Portugal  /  158 compteurs  •  Test 2014', x=.065, ha='left', weight='bold', fontsize=16)
for key, label, color in [('mw','Mesures','#142f4a'),('ar','AR(9)','#00857f'),('par','PAR-AG','#cb6224')]:
    a.plot(df.index[:56],df[key].iloc[:56],label=label,color=color,lw=1.8)
a.set_ylabel('Charge moyenne (MW)')
a.legend(ncol=3, loc='upper right',frameon=False)
a.set_ylim(top=138)
a.set_title('Huit premières semaines',loc='left')
mae=df[['ar','par','weekly']].sub(df.mw,axis=0).abs().mean()
bars=b.barh(['AR(9)','PAR-AG','J−7'],mae,color=['#00857f','#cb6224','#8094a9'],height=.55)
b.invert_yaxis()
b.bar_label(bars,labels=[f'{v:.3f}'.replace('.',',') for v in mae],padding=6)
b.set_xlim(0,4.8)
b.set_title('Erreur absolue moyenne sur les 365 jours (MW)',loc='left')
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
a.grid(axis='y',alpha=.2)
fig.savefig('results.png',dpi=120)
