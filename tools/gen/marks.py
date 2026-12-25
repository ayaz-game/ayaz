"""Знаковые здания, сделанные вручную: каждое собирается отдельно и встаёт на своё настоящее место в настоящий размер"""
import sys,math;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,mb,kit,random
def grab(f):
    """выполнить построение и забрать всё, что оно добавило"""
    S=dict(mb.A);mb.A.clear();n=[len(mb.COL),len(kit.PROPS),len(kit.FIRES),len(kit.GLOW),len(kit.LIGHTS)];f()
    g={k:{q:np.concatenate(v[q]) for q in'pnuct'} for k,v in mb.A.items() if v['p']};L=(mb.COL,kit.PROPS,kit.FIRES,kit.GLOW,kit.LIGHTS);o=dict(g=g,**{k:l[i:] for k,l,i in zip(('col','props','fires','glow','lights'),L,n)})
    for l,i in zip(L,n): del l[i:]
    mb.A.clear();mb.A.update(S);return o
def bb(o,ymin=1.5): 
    P=np.concatenate([d['p'] for (a,m),d in o['g'].items() if m not in('ground','leaf')]);q=P[P[:,1]>ymin];return q.min(0),q.max(0)
def realbb(ids):
    import realmap as RM
    P=np.concatenate([np.array(b['p']) for b in RM.load()['b'] if b['i'] in ids]);h=max(b['h'] for b in RM.load()['b'] if b['i'] in ids);return P.min(0),P.max(0),h
if __name__=='__main__':
    import skyline as SK,syganak as SY,town as TW,city
    from kit import shifted
    F=dict(lights=(SK.lights,[0]),emerald=(SK.emerald,[7704,7941]),rail=(SK.rail,[8072]),kmg=(SK.kmg,[]),gold=(SK.gold,[7630,7967]),north=(SK.north,[]),akorda=(lambda:SK.akorda(502,0),[7664]),cordon=(SK.cordon,[]),sfar=(SY.far,[]),ministry=(SY.ministry,[]),adpf=(SY.adp_front,[]),talan=(TW.talan,[7594]),moscow=(TW.moscow,[7979]),beijing=(TW.beijing,[45]),gate=(TW.kmg_gate,[]),khan=(lambda:SK.khan(-1026,3),[8043]),khin=(TW.khan_in,[8043]),gallery=(TW.gallery,[]))
    for k,(f,ids) in F.items():
        try: o=grab(f);a,b=bb(o);print(k,'x',a[0].round(),b[0].round(),'z',a[2].round(),b[2].round(),'h',b[1].round(),'кол',len(o['col']),'|',sorted({x[0] for x in o['g']}),end=' ')
        except Exception as e: print(k,'!!',repr(e)[:90]);continue
        if ids: a,b,h=realbb(ids);print('=> x',a[0].round(),b[0].round(),'z',a[1].round(),b[1].round(),'h',h)
        else: print()
