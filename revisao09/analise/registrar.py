"""Registro geométrico do verso sobre a foto 07. Estimativa óptica, em mm.

O plano cartesiano adotado é o da frente, com a rede à direita e Y para baixo.
O código conserva os originais. A altura dos corpos produz paralaxe.
"""
import csv,sys,json
from pathlib import Path
import cv2 as cv
import numpy as np
R=Path(__file__).resolve().parents[2]
DIR=R/'.local/analise/registro'
BASE=R/'revisao09/dados'
PPM=30
CANTO=np.float32([[72,1173],[2633,1178],[2688,3144],[8,3148]])
ALVO=np.float32([[100,0],[0,0],[0,75],[100,75]])
H7=cv.getPerspectiveTransform(CANTO,ALVO)
def foto(i):
    return cv.imread(str(R/f'fotos/originais/{i:02d}.jpg'))
def projetar(h,p):
    return cv.perspectiveTransform(np.float64(p).reshape(-1,1,2),h).reshape(-1,2)
def executar():
    DIR.mkdir(parents=True,exist_ok=True)
    cv.setNumThreads(4)
    cv.setRNGSeed(1234)
    sift=cv.SIFT_create(nfeatures=20000,contrastThreshold=0.018,edgeThreshold=13)
    def pontos(im,mask=None):
        gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        keys,desc=sift.detectAndCompute(gray,mask)
        return np.float32([k.pt for k in keys]),np.sqrt(desc/(desc.sum(axis=1)[:,None]+1e-8))
    im=foto(7)
    mask=np.zeros(im.shape[:2],np.uint8)
    cv.fillConvexPoly(mask,np.int32(CANTO),255)
    p7,d7=pontos(im,mask)
    escala=np.diag([PPM,PPM,1])
    bf=cv.BFMatcher()
    with (BASE/'registro.csv').open('w',encoding='utf8',newline='') as f:
        c=csv.writer(f,delimiter=';',lineterminator='\n')
        c.writerow(['foto','pares','inliers','erro_mediano_mm','p90_mm','H_pixel_para_mm'])
        for i in [7,8,9,2,15,16,17,18,19,20,21,22,23]:
            src=foto(i)
            if i==7:
                h=H7
                n=k=0
                e=[0,0]
            else:
                p,d=pontos(src)
                pairs=[(a.queryIdx,a.trainIdx) for a,b in bf.knnMatch(d,d7,k=2) if a.distance<.804*b.distance]
                n=len(pairs)
                a,b=np.int32(pairs).T
                h0,ok=cv.findHomography(p[a],p7[b],cv.USAC_MAGSAC,6.0,maxIters=50000,confidence=0.9999)
                k=int(ok.sum()) if ok is not None else 0
                if k<8:
                    print('Sem ajuste',i,n,k)
                    continue
                h=H7@h0
                h=h/h[2,2]
                e=np.percentile(np.linalg.norm(projetar(h,p[a])-projetar(H7,p7[b]),axis=1)[ok.ravel()==1],[50,90]).round(3).tolist()
            print(i,n,k,e,flush=True)
            c.writerow([i,n,k,*e,json.dumps(h.round(10).tolist())])
            plano=cv.warpPerspective(src,escala@h,(100*PPM,75*PPM),flags=cv.INTER_CUBIC)
            cv.imwrite(str(DIR/f'{i:02d}.jpg'),plano,[cv.IMWRITE_JPEG_QUALITY,98])
            if i==7:
                for u in range(101):
                    for v in range(76):
                        x,y=u*PPM,v*PPM
                        if u%5==v%5==0:
                            cv.line(plano,(x-12,y),(x+12,y),(0,210,255))
                            cv.line(plano,(x,y-12),(x,y+12),(0,210,255))
                            cv.putText(plano,f'{u},{v}',(x+1,y-3),0,.41,(0,255,255),1,cv.LINE_AA)
                        else: cv.circle(plano,(x,y),1,(0,60,255),-1)
                cv.imwrite(str(DIR/'grade.jpg'),plano,[cv.IMWRITE_JPEG_QUALITY,98])
if __name__=='__main__':
    executar()
