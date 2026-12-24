"""contact sheet from the finished file: python3 hojaf.py out.jpg cols width from to step [from to step …]"""
import subprocess,numpy as np,cv2,sys
F='/home/claude/yt/long/Ahn Jung-geun la historia real 1080p.mp4'; out,C,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); H=W*9//16; a=list(map(float,sys.argv[4:])); g=[]
for i in range(0,len(a),3):
    f,t,s=a[i:i+3]; n=int(round((t-f)/s)); o=subprocess.run(['ffmpeg','-v','error','-ss',str(f),'-t',str(t-f),'-i',F,'-vf',f'fps=1/{s}:start_time=0:round=down,scale={W}:{H}:flags=area,format=bgr24','-f','rawvideo','-'],capture_output=True).stdout
    for k in range(len(o)//(W*H*3)):
        im=np.frombuffer(o[k*W*H*3:(k+1)*W*H*3],np.uint8).reshape(H,W,3).copy(); T=f+k*s; q=f"{int(T//60)}:{T%60:04.1f}"; cv2.putText(im,q,(5,15),0,.45,(0,0,0),3); cv2.putText(im,q,(5,15),0,.45,(80,255,255),1); g.append(im)
g+=[np.zeros((H,W,3),np.uint8)]*(-len(g)%C); cv2.imwrite(out,np.vstack([np.hstack(g[i:i+C]) for i in range(0,len(g),C)]),[1,88]); print(len(g))
