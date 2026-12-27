"""Two floors of a 36 by 24 m tenement with fifteen flats round a common hall, for houses 0025 and 0678."""
from flats import *

EDGES=[-13.9+7.93*k for k in range(5)]
def tenement(h,looks):
    """Fifteen flats of four round a common hall on two floors of a 36 by 24 m house.
    The hall lies between Y -5.3 and 5.3 on both floors, the entrance takes the place of the sixteenth flat."""
    n=0
    for j in range(2):
        for front in (True,False):
            for k in range(4):
                if j==0 and front and k==1:
                    continue
                flat_d(h,j,EDGES[k]+(3.75 if front else 4.17),front,*looks[n%len(looks)],left=3.68,off=4.5)
                n+=1
        with place((0,0,3.2*j)):
            for x in EDGES[:4]:
                h.wall_y(x,5.45,11.8)
                h.wall_y(x,-11.8,-5.45)
            for x in (-9.5,0,9.5):
                for s in (-1,1):
                    asset('post_lamp',x,s*4.4,0,s*pi/2)
        h.walk(j,(-14.9,-3.6),(-14.9,3.6),'landing %d'%j)
        h.walk(j,(-14.9,0),(15.6,0),'hall %d'%j)
