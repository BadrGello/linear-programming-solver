
import numpy as np
class LPSolver:
    def __init__(self):
        pass
    def Simplex(self,input,maxmize):
        print(input)
        n=input.shape[0]
        m=input.shape[1]
        basicIndex=[]
        pivotsIndex=[]
        output=[]
        outputBasicIndex=[]
        outputPivot=[]
        optimal=False
        while(True):
            maxn,minn,imax,imin=self.getMaxMIN(input[0],m)
            pivot=0
            ipivot=0
            if(maxmize):
                pivot=minn
                ipivot=imin
                if pivot>=0:
                    optimal=True
                    break

            else:
                pivot=maxn
                ipivot=imax
                if pivot<=0:
                    optimal=True
                    break
            if len(basicIndex) < n - 1:
                basicVariable,input=self.swapPivot(input,n,m,ipivot,basicIndex)
                if basicVariable==-1:
                    break
                basicIndex.append(basicVariable)
                pivotsIndex.append(ipivot)
                output.append(input.copy())
                outputBasicIndex.append(basicIndex.copy())
                outputPivot.append(pivotsIndex.copy())
            else:
                break
        z=input[0][m-1]
        x=[]
        for i in basicIndex:
            x.append(input[i][m-1])
        print(z)
        print(optimal)
        return (
            z,
            x,
            optimal,
            output,
            outputBasicIndex,
            outputPivot
        )

    def getMaxMIN(self,input,m):
        maxn=input[0]
        minn=input[0]
        imax=0
        imin=0
        for i in range(m):
            if input[i]<minn:
                minn=input[i]
                imin=i
            if input[i]>maxn:
                maxn=input[i]
                imax=i 
        return maxn,minn,imax,imin
     
    def swapPivot(self,input,n,m,ipivot,basicIndex):
        iMinRatio = self.getMinRatio(input,n,m,ipivot,basicIndex)
        if iMinRatio==-1:
            return iMinRatio,input
        input[iMinRatio] = input[iMinRatio] /input[iMinRatio][ipivot]
        for i in range(n):
            if i==iMinRatio:
                continue
            multiply = input[i][ipivot]
            input[i] -= multiply*input[iMinRatio]
        return iMinRatio,input
    
    def getMinRatio(self,input,n,m,ipivot,basicIndex):
        z=1
        minRatio=-1
        iMinRatio=-1
        for i in range(1,n):
            if i in basicIndex:
                continue
            ratio = input[i][m-1]/(float)(input[i][ipivot])
            if(ratio<0):
                continue
            if ratio<minRatio or z==1:
                z =z+1
                minRatio=ratio
                iMinRatio=i
        return iMinRatio
#x=LPSolver()
#y=np.array([[-3,-5,0,0,0,0],[1,0,1,0,0,4],[0,2,0,1,0,12],[3,2,0,0,1,18]])
#z,x1,a,b,c,d=x.Simplex(y,True)
#print(b[1])
