"""Figuras dos campos salvos e diagnóstico das forças da nova campanha CFD."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'dados_revisao/cfd_forcas_reintegradas'
FIG = ROOT/'figuras'


def main():
    fig = plt.figure(figsize=(10.2, 4.0), layout='constrained')
    norm = Normalize(-2, 1)
    cmap = plt.get_cmap('coolwarm')
    for index, label in enumerate(['02_modificado_a_sem_paineis', '02_modificado_b_com_paineis']):
        a = np.load(DATA/(label+'_superficie.npz'))
        points, faces = a['points'], a['faces']
        assert np.max(points[:,0]) < 3 and np.min(points[:,0]) > -4
        verts = points[faces]
        ax = fig.add_subplot(1, 2, index+1, projection='3d')
        collection = Poly3DCollection(verts, facecolors=cmap(norm(a['p']/(.5*22.222222**2))),
                                      linewidths=0, edgecolors='none', rasterized=True)
        ax.add_collection3d(collection)
        ax.set(xlim=(-3.6,2.6),ylim=(-1.4,1.4),zlim=(0,2.8),
               title=('Sem painéis' if index==0 else 'Com painéis')+' · iteração 8500')
        ax.set_box_aspect((6.2,2.8,2.8))
        ax.view_init(elev=23, azim=-55)
        ax.set_axis_off()
    fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap), ax=fig.axes, shrink=.7,
                 label=r'$C_p=p_{cin}/(U_\infty^2/2)$ · escala limitada a [−2, 1]')
    fig.savefig(FIG/'cfd_atual_cp.png',dpi=170)
    plt.close(fig)
    a = np.load(DATA/'equipado_corte_y0.npz')
    points, faces = a['points'], a['faces']
    centers = points[faces].mean(axis=1)
    select=(centers[:,0]>-10)&(centers[:,0]<4)&(centers[:,2]<4)
    faces=faces[select]
    speed=np.linalg.norm(a['U'][select],axis=1)
    fig, ax = plt.subplots(figsize=(10,3.3),layout='constrained')
    art=ax.tripcolor(points[:,0],points[:,2],triangles=faces,facecolors=speed,
                     shading='flat',cmap='viridis',vmin=0,vmax=45)
    ax.set(xlim=(-10,4),ylim=(0,3.6),xlabel='x [m]',ylabel='z [m]',
           title='Configuração equipada · corte y = 0 · iteração 8500 · escoamento ←')
    ax.set_aspect('equal')
    fig.colorbar(art,ax=ax,label='Velocidade [m/s]')
    fig.savefig(FIG/'cfd_atual_velocidade.png',dpi=180)
    plt.close(fig)
    forces=json.loads((DATA/'forcas.json').read_text())
    a=forces['02_modificado_a_sem_paineis']['8500']['total']
    b=forces['02_modificado_b_com_paineis']['8500']
    assert abs(b['corpo']['Cd']+b['paineis']['Cd']-b['total']['Cd'])<1e-8
    assert abs(b['total']['Cd']-.469111294)<1e-8
    fig,axes=plt.subplots(1,2,figsize=(9,3.4),layout='constrained')
    labels=['Sem painéis','Com painéis']
    pressure=[a['pressure'],b['total']['pressure']]
    viscous=[a['viscous'],b['total']['viscous']]
    axes[0].bar(labels,pressure,label='Pressão',color='#2365a0')
    axes[0].bar(labels,viscous,bottom=pressure,label='Viscoso',color='#e88e31')
    axes[0].set(ylabel='$C_d$',title='Mecanismos · última iteração')
    axes[0].legend(fontsize=8)
    axes[1].bar(['Carroceria','Painéis','Total'],[b[k]['Cd'] for k in ['corpo','paineis','total']],color=['#2365a0','#e88e31','#64748b'])
    axes[1].set(ylabel='$C_d$ na mesma área de referência',title='Superfícies · configuração equipada')
    for i,k in enumerate(['corpo','paineis','total']):
        axes[1].text(i,b[k]['Cd']+.008,f"{b[k]['Cd']:.4f}".replace('.',','),ha='center',fontsize=8)
    axes[1].set_ylim(0,.53)
    fig.savefig(FIG/'cfd_atual_forcas.png',dpi=180)
    plt.close(fig)
    receipt=dict(iteration=8500,physical_time_average=False,
                 force_monitor_includes_panels=True,
                 total_cd=b['total']['Cd'], original_monitor_final_cd=.469111294,
                 surface_sum_error=b['corpo']['Cd']+b['paineis']['Cd']-b['total']['Cd'],
                 pressure_share=b['total']['pressure']/b['total']['Cd'],
                 direct_panel_share=b['paineis']['Cd']/b['total']['Cd'])
    (DATA/'auditoria_superficies.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__ == '__main__':
    main()
