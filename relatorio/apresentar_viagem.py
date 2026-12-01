"""Apresentação dos resultados geográficos, sem recalcular a viagem."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from revisar_viagem import OUT,ROOT,write_tables,nominal_speed


def main():
    result=json.loads((OUT/'viagem_geografica.json').read_text())
    write_tables(result)
    table=ROOT/'relatorio/tabela_viagem_geografica.tex'
    text=table.read_text().replace('{p{3.3cm}rrrrp{2.3cm}}',
        r'{>{\raggedright\arraybackslash}p{3.3cm}rrrr>{\raggedright\arraybackslash}p{2.3cm}}')
    table.write_text(text)
    fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
    for weather,label,color in [('clear','Céu limpo','#e8590c'),('era5','ERA5','#1f5fbf')]:
        df=pd.read_csv(OUT/f'viagem_{weather}_{nominal_speed()}_semanal1.csv')
        axes[0].plot(df.elapsed_days,df.distance_km,label=label,color=color,lw=1.8)
        # A amostra é horária, além do último passo de falha/chegada. Não
        # chamar esse mínimo amostral de mínimo de todos os passos de 5 min.
        df['day']=np.floor(df.elapsed_days)
        lower=df.groupby('day',as_index=False).agg(elapsed_days=('elapsed_days','max'),soc_s=('soc_s','min'))
        axes[1].plot(lower.elapsed_days,lower.soc_s*100,label=label,color=color,lw=1.3)
        axes[1].scatter([df.elapsed_days.iloc[-1]],[df.soc_s.iloc[-1]*100],s=25,color=color,zorder=5)
    axes[0].axhline(7000,color='gray',ls=':',lw=.8)
    axes[0].set(xlabel='Dias desde 21/06/2025',ylabel='Distância acumulada [km]')
    axes[1].set(xlabel='Dias desde 21/06/2025',ylabel='Menor SOC horário de cada dia [%]',ylim=(0,103))
    axes[1].axhline(20,color='k',ls='--',lw=.8,label='Reserva 20%')
    for ax in axes:ax.legend(fontsize=8);ax.grid(alpha=.2)
    fig.savefig(ROOT/'relatorio/figuras/revisao_viagem_geografica.png',dpi=170);plt.close(fig)
    macro=ROOT/'relatorio/valores_i29.tex'
    macro.write_text(macro.read_text().replace('Item 29 —','Item 29:'))
    files=[OUT/'viagem_geografica.json',OUT/f'viagem_clear_{nominal_speed()}_semanal1.csv',OUT/f'viagem_era5_{nominal_speed()}_semanal1.csv',Path(__file__)]
    receipt={'scope':'presentation only; hourly sampled minima, not new simulations',
             'inputs_sha256':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}
    (OUT/'apresentacao_viagem.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
