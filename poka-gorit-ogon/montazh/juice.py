import cv2,numpy as np
P=[[(402,238),(500,232),(605,228),(600,270),(575,320),(540,342),(505,350),(470,338),(430,305),(410,270)],[(150,440),(230,447),(312,462),(305,500),(280,535),(245,558),(215,545),(180,515),(155,475)],[(318,455),(478,452),(484,470),(492,500),(470,535),(430,570),(395,575),(355,560),(328,525),(315,490)]]
D='/home/user/michik-design/poka-gorit-ogon/film-2/'
for s,o in (('fr9.png','7-bez-svechi'),('fr9c.png','7-nachalo')):
    i=cv2.imread(s).astype(np.float32)/255; m=np.zeros(i.shape[:2],np.float32)
    for p in P: cv2.fillPoly(m,[(np.array(p,np.float32)*(16/3)+np.array([480,660])*16).round().astype(np.int32)],1.0,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(np.clip(m,0,1),(0,0),1.0)[...,None]; l=i.max(2,keepdims=True)
    j=np.clip((.42+.62*l)*np.array([.06,.50,1.0]),0,1)+np.clip(l-.8,0,1)*np.array([.4,.4,.2])
    r=i*(1-.94*m)+j*.94*m; cv2.imwrite(D+o+'.jpg',np.clip(r*255,0,255).astype(np.uint8),[1,93])
cv2.imwrite('o.png',cv2.resize(cv2.imread(D+'7-nachalo.jpg')[560:1160,240:1000],None,fx=1.5,fy=1.5))
