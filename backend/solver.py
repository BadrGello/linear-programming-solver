import sympy as sp
import numpy as np
class LPSolver:
    def __init__(self):
        self.M=sp.symbols('m')
    
    def solver(self,data):
        print(data)
        if data["method"]=="Simplex":
            input,maxmize=self.simplexData(data)
            self.Simplex(input,maxmize)
        elif data["method"]=="Big-M":
            input,maxmize,artificialVariables=self.BigMData(data)
            self.BigM(input,maxmize,artificialVariables)

    def BigMData(self,data):
        artificialVariables=[]
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
        for i in range(data["constraintsNumber"]):
            if data["inequalities"][i]=='≥':
                data["objective"].append(0)
                data["objective"].append(self.M)
                artificialVariables.append(i)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,-1)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            elif data["inequalities"][i]=='=':
                data["objective"].append(self.M)
                artificialVariables.append(i)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            else:
                data["objective"].append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
        data["objective"].append(0)
        
        for i in artificialVariables:
            for j in range(len(data["constraints"][i])):
                data["objective"][j] =data["objective"][j] -self.M*data["constraints"][i][j]

        for i in range(len(artificialVariables)):
            artificialVariables[i] += 1
        maxmize=False
        if data["functionType"]=="Max":
            maxmize=True
        input=[]
        input.append(data["objective"])
        for i in range(data["constraintsNumber"]):
            input.append(data["constraints"][i])
        input = [[sp.Float(value) if isinstance(value, (int, float)) else value for value in row] for row in input]
        input_array = np.empty((len(input), len(input[1])), dtype=object)

        # Fill the NumPy array with the values
        for i, row in enumerate(input):
            for j, value in enumerate(row):
                input_array[i][j] = value
        print (input_array)
        return input_array,maxmize,artificialVariables


    def simplexData(self,data):
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
        for i in range(data["constraintsNumber"]+1):
            data["objective"].append(0)
        for i in range(data["constraintsNumber"]):
            for j in range(data["constraintsNumber"]):
                if j==i:
                    data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                else:
                    data["constraints"][j].insert(len(data["constraints"][j])-1,0)
        maxmize=False
        if data["functionType"]=="Max":
            maxmize=True
        input=[]
        input.append(data["objective"])
        for i in range(data["constraintsNumber"]):
            input.append(data["constraints"][i])
        input = [[float(value) for value in row] for row in input]
        input=np.array(input)
        return input,maxmize

    def BigM(self,input,maxmize,artificialVariables):
        z,x,optimal,output,outputBasicIndex,outputPivot=self.Simplex(input,maxmize)
        for variable in artificialVariables:
            if variable in outputBasicIndex[len(outputBasicIndex)-1]:
                continue
            else :
                optimal=False
        return (
            z,
            x,
            optimal,
            output,
            outputBasicIndex,
            outputPivot
        )

    def Simplex(self,input,maxmize):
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
                if isinstance(pivot, sp.Basic):  # Check if pivot is a SymPy expression
                    pivot = pivot.subs(self.M, float('inf')) if pivot.has(self.M) else pivot
                if pivot>=0:
                    optimal=True
                    break

            else:
                pivot=maxn
                ipivot=imax
                if isinstance(pivot, sp.Basic):  # Check if pivot is a SymPy expression
                    pivot = pivot.subs(self.M, float('inf')) if pivot.has(self.M) else pivot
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
            if input[i] is None:
                continue
            current_value = input[i].subs(self.M, float('inf')) if input[i].has(self.M) else input[i]
            current_min = minn.subs(self.M, float('inf')) if minn.has(self.M) else minn
            current_max = maxn.subs(self.M, float('inf')) if maxn.has(self.M) else maxn
            if current_value<current_min:
                minn=input[i]
                imin=i
            if current_value>current_max:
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
            ratio = input[i][m-1]/input[i][ipivot]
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
