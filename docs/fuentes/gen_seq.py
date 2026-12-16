import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['font.family']='DejaVu Sans'
fig,ax=plt.subplots(figsize=(13,12.5)); ax.set_xlim(0,13); ax.set_ylim(0,12.5); ax.axis('off')
X1,X2=3.2,9.8
def head(x,t,c):
    ax.add_patch(FancyBboxPatch((x-1.6,11.5),3.2,0.75,boxstyle='round,pad=0.05',fc=c,ec='#2D3748',lw=1.5))
    ax.text(x,11.87,t,ha='center',va='center',fontsize=12.5,weight='bold',color='white')
head(X1,'JUGADOR 1 · Anfitrión\n(puerto 0)','#2B6CB0'); head(X2,'JUGADOR 2 · Invitado\n(puerto 1)','#C05621')
for x in (X1,X2): ax.plot([x,x],[0.3,11.5],ls='--',color='#A0AEC0',lw=1.4)
def band(y0,y1,t,c):
    ax.add_patch(plt.Rectangle((0.2,y0),12.6,y1-y0,fc=c,ec='none',alpha=0.55,zorder=0))
    ax.text(0.35,y1-0.18,t,fontsize=11,weight='bold',color='#2D3748',va='top')
def msg(y,a,b,t,col='#2D3748',both=False):
    xa,xb=(X1,X2) if a==1 else (X2,X1)
    ax.annotate('',xy=(xb,y),xytext=(xa,y),arrowprops=dict(arrowstyle='<|-|>' if both else '-|>',color=col,lw=1.8))
    ax.text((X1+X2)/2,y+0.09,t,ha='center',va='bottom',fontsize=10.2,color=col)
def note(x,y,t,c='#FEFCBF'):
    ax.text(x,y,t,ha='center',va='center',fontsize=9.6,bbox=dict(boxstyle='round,pad=0.35',fc=c,ec='#B7791F',lw=1))
band(9.3,11.3,'1 · DESCUBRIMIENTO','#E9D8FD')
msg(10.55,2,1,'UDP broadcast «¿quién juega?»  (puerto 7778)')
msg(10.0,1,2,'Respuesta  NEOGEO! | nombre | juego | 7777')
msg(9.5,2,1,'Conexión TCP 7777  (o Bluetooth RFCOMM con UUID propio)',col='#6B46C1')
band(6.35,9.2,'2 · SALUDO (NetSession.host / guest)','#BEE3F8')
msg(8.45,1,2,'MAGIC 0x4B4F4631 · versión · nombre del juego')
msg(7.95,2,1,'1 = tengo el juego   ·   0 + motivo = error (falta ROM / versión)')
msg(7.45,1,2,'«P» + tiempo   ×9 pings   (el invitado responde «O»)',both=True)
note((X1+X2)/2,7.0,'Anfitrión toma la mediana del RTT:\nretardo d = ceil((RTT/2 + 8 ms) / 16.67 ms), limitado a 2–12 cuadros')
msg(6.42,1,2,'«S» + d  (retardo de botones acordado)')
band(4.45,6.25,'3 · ESTADO INICIAL IDÉNTICO','#C6F6D5')
note(X1,5.62,'1 cuadro de\ncalentamiento'); note(X2,5.62,'1 cuadro de\ncalentamiento')
msg(4.95,1,2,'«T» + estado guardado de FBNeo (comprimido con Deflater)')
note(X2,4.62,'carga el estado → ambos\nteléfonos quedan idénticos',c='#C6F6D5')
band(0.4,4.35,'4 · BUCLE LOCKSTEP (cada cuadro f, ≈ 60 veces por segundo)','#FEEBC8')
msg(3.55,1,2,'«I» · cuadro f+d · botones del J1',both=False)
msg(3.05,2,1,'«I» · cuadro f+d · botones del J2')
note(X1,2.35,'espera los botones del J2\n(máx. 10 s)'); note(X2,2.35,'espera los botones del J1\n(máx. 10 s)')
note((X1+X2)/2,1.55,'Ambos: pads[0] = botones J1 → puerto 0   ·   pads[1] = botones J2 → puerto 1\nnativeRunFrame() → los dos juegos avanzan igual (determinista)',c='#C6F6D5')
msg(0.8,1,2,'«Q» al salir  →  el otro muestra «El otro jugador salió de la partida»',col='#C53030',both=True)
fig.suptitle('Protocolo de partida 1 vs 1 · sincronización «lockstep»',fontsize=16,weight='bold',y=0.985)
plt.tight_layout(rect=(0,0,1,0.97)); fig.savefig('img/diagrama-red-lockstep.png',dpi=120)
