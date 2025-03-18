import sympy as sp
import numpy as np
#output 
#{
#   "z":                                    (value of the optimal solution)
#   "x":                                    (values of basic variables (index 0 the value of row 1))
#   "optimal":                              (true or false false = infeasible)
#   "output":                               (3d array every index is the table of a step)
#   "outputBasicIndex":                     (2d array every index array of indices of the rows that got swapped)
#   "outputPivot":                          (2d array every index array of indices of the columns that got swapped)
#
#}
class LPSolver:
    def __init__(self):
        self.M=sp.symbols('m')
    
    def solver(self,data):
        print(data)
        if data["method"]=="Simplex":
            input,maxmize=self.simplexData(data)
            return self.Simplex(input,maxmize)
        elif data["method"]=="Big-M":
            input,maxmize,artificialVariables=self.BigMData(data)
            return self.BigM(input,maxmize,artificialVariables)
        elif  data["method"]=="Two-Phase":
            input,maxmize,artificialVariables=self.twoPhaseData(data)
            return self.twoPhase(input,maxmize,artificialVariables,data)

    def twoPhaseData(self,data):
        artificialVariables=[]
        lostObjective =[]
        for i in range(data["variablesNumber"]):
            lostObjective.append(0)
            if data ["unrestrictedSignVariables"][i]==1:
                lostObjective.append(0)
        for i in range(data["constraintsNumber"]):
            if data["inequalities"][i]=='≥':
                lostObjective.append(0)
                lostObjective.append(-1)
                artificialVariables.append(i)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,-1)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            elif data["inequalities"][i]=='=':
                lostObjective.append(-1)
                artificialVariables.append(i)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            else:
                lostObjective.append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
        lostObjective.append(0)

        for i in artificialVariables:
            for j in range(len(data["constraints"][i])):
                    lostObjective[j] =lostObjective[j] +data["constraints"][i][j]
        for i in range(len(artificialVariables)):
            artificialVariables[i] += 1
        input=[]
        input.append(lostObjective)
        for i in range(data["constraintsNumber"]):
            input.append(data["constraints"][i])
        input = [[float(value) for value in row] for row in input]
        input = np.array(input)
        maxmize=False
        if data["functionType"]=="Max":
            maxmize=True
        return input,maxmize,artificialVariables

    def BigMData(self,data):
        artificialVariables=[]
        numOfUnresricted=0
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
        for i in range(data["variablesNumber"]):
            if data ["unrestrictedSignVariables"][i]==1:
                data["objective"].insert(i+1+numOfUnresricted,data["objective"][i+numOfUnresricted] *(-1))
                numOfUnresricted +=1
        for i in range(data["constraintsNumber"]):
            if data["inequalities"][i]=='≥':
                data["objective"].append(0)
                if data['functionType']== 'Max':
                    data["objective"].append(self.M)
                else :
                    data["objective"].append(-self.M)
                artificialVariables.append(i)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,-1)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            elif data["inequalities"][i]=='=':
                if data['functionType']== 'Max':
                    data["objective"].append(self.M)
                else :
                    data["objective"].append(-self.M)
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
                if data['functionType']== 'Max':
                    data["objective"][j] =data["objective"][j] -self.M*data["constraints"][i][j]
                else :
                    data["objective"][j] =data["objective"][j] +self.M*data["constraints"][i][j]
                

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

    def secondPhaseData(self,input,BasicIndex,Pivot,data):
        firstRow=[]
        numOfUnresricted=0
        artificialVariables=[]
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
            if data ["unrestrictedSignVariables"][i]==1:
                data["objective"].insert(i+1+numOfUnresricted,data["objective"][i+numOfUnresricted] *(-1))
                numOfUnresricted +=1
        for i in range(data["constraintsNumber"]):
            if data["inequalities"][i]=='≥':
                data["objective"].append(0)
                data["objective"].append(0)
                artificialVariables.append(len(data["objective"])-1)
            elif data["inequalities"][i]=='=':
                data["objective"].append(0)
                artificialVariables.append(len(data["objective"])-1)
            else:
                data["objective"].append(0)
        data["objective"].append(0)
        for i in range(len(input[0])):
            input[0][i]=data["objective"][i]
        for i in range(len(Pivot)):
            input[0]=input[0]-input[0][Pivot[i]]*input[BasicIndex[i]]
        
        input_array=[]
        for row in input:
            array=[]
            for i in range(len(row)):
                if i in artificialVariables:
                    continue
                array.append(row[i])
            input_array.append(array.copy())
        input_array = [[float(value) for value in row] for row in input_array]
        input_array=np.array(input_array)
        return input_array

    def twoPhase(self,input,maxmize,artificialVariables,data):
        firstPhaseData=self.Simplex(input,False)
        print("first phase data")
        print(firstPhaseData)
        for variable in artificialVariables:
            if variable in firstPhaseData["outputBasicIndex"][len(firstPhaseData["outputBasicIndex"])-1]:
                continue
            else :
                firstPhaseData["optimal"]=False
        if firstPhaseData["optimal"]:
            secondPhaseInput=self.secondPhaseData(firstPhaseData["output"][len(firstPhaseData["output"])-1],firstPhaseData["outputBasicIndex"][len(firstPhaseData["outputBasicIndex"])-1],firstPhaseData["outputPivot"][len(firstPhaseData["outputPivot"])-1],data)
            secondPhaseData= self.Simplex(secondPhaseInput,maxmize)
            output=[]
            outputBasicIndex=[]
            outputPivot=[]
            for i in range(len(firstPhaseData["output"])):
                output.append(firstPhaseData["output"][i])
                outputBasicIndex.append(firstPhaseData["outputBasicIndex"])
                outputPivot.append(firstPhaseData["outputPivot"])
            for i in range(len(secondPhaseData["output"])):
                output.append(secondPhaseData["output"][i])
                outputBasicIndex.append(secondPhaseData["outputBasicIndex"])
                outputPivot.append(secondPhaseData["outputPivot"])

            return{
                "z":secondPhaseData["z"] ,
                "x": secondPhaseData["x"]  ,
                "optimal": secondPhaseData["optimal"] ,
                "output":output ,
                "outputBasicIndex":outputBasicIndex ,
                "outputPivot":outputPivot ,
            }
        else :
            return{
                "z":z ,
                "x": x  ,
                "optimal":optimal ,
                "output":output ,
                "outputBasicIndex":outputBasicIndex ,
                "outputPivot":outputPivot ,
                }

    def BigM(self,input,maxmize,artificialVariables):
        print(input)
        outputData=self.Simplex(input,maxmize)
        for variable in artificialVariables:
            if variable in outputData["outputBasicIndex"][len(outputData["outputBasicIndex"])-1]:
                continue
            else :
                outputData["optimal"]=False
        return outputData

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
        for i in range(1,n):
            x.append(input[i][m-1])
        print(z)
        print(optimal)
        print(output)
        return{
                "z":z ,
                "x": x  ,
                "optimal":optimal ,
                "output":output ,
                "outputBasicIndex":outputBasicIndex ,
                "outputPivot":outputPivot ,
                }

    def getMaxMIN(self,input,m):
        maxn=input[0]
        minn=input[0]
        imax=0
        imin=0
        for i in range(m-1):
            if input[i] is None:
                continue
            
            current_min=input[i]-minn
            if isinstance(current_min, sp.Basic):  # Check if input[i] is a SymPy expression
                current_min = current_min.subs(self.M, float('inf')) if current_min.has(self.M) else current_min
            else:
                current_min = current_min

            current_max=maxn-input[i]
            if isinstance(current_max, sp.Basic):  # Check if input[i] is a SymPy expression
                current_max = current_max.subs(self.M, float('inf')) if current_max.has(self.M) else current_max
            else:
                current_max = current_max
            
            if current_min<0:
                minn=input[i]
                imin=i
            if current_max<0:
                maxn=input[i]
                imax=i 
        return maxn,minn,imax,imin
    
     
    def swapPivot(self,input,n,m,ipivot,basicIndex):
        iMinRatio = self.getMinRatio(input,n,m,ipivot,basicIndex)
        if iMinRatio==-1:
            return iMinRatio,input
        input[iMinRatio] = input[iMinRatio] /input[iMinRatio][ipivot]
        for i in range(n):
            if i==2:
                print("before swap")
                print(input[i])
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
            if i in basicIndex or input[i][ipivot]==0:
                continue
            ratio = input[i][m-1]/input[i][ipivot]
            if isinstance(ratio, sp.Basic):  # Check if input[i] is a SymPy expression
                current_value = ratio.subs(self.M, float('inf')) if ratio.has(self.M) else ratio
            else:
                current_value = ratio
            
            current_min=ratio-minRatio
            if isinstance(current_min, sp.Basic):  # Check if input[i] is a SymPy expression
                current_min = current_min.subs(self.M, float('inf')) if current_min.has(self.M) else current_min
            else:
                current_min = current_min

            if(current_value<0):
                continue
            if current_min<0 or z==1:
                z =z+1
                minRatio=ratio
                iMinRatio=i
        return iMinRatio

class GPSolver:
    def __init__(self):
        pass

    def solve(self,data):
        input,maxmize=self.dataProcessing(data)

        numOfGoals=data["numberOfGoals"]
        satisfied=[]
        n=input.shape[0]
        m=input.shape[1]
        basicIndex=[]
        pivotsIndex=[]
        output=[]
        outputBasicIndex=[]
        outputPivot=[]
        optimal=False
        for i in range(numOfGoals):
            while(True):
                maxn,minn,imax,imin=self.getMaxMIN(input[i],m,self.getZeros(input,i))
                pivot=maxn
                ipivot=imax
                if isinstance(pivot, sp.Basic):  
                    # Replace any symbolic variable with infinity
                    for symbol in pivot.free_symbols:
                        pivot = pivot.subs(symbol, float('inf'))
                else:
                    # If not a SymPy expression, retain its value
                    pivot = pivot
                if pivot<=0:
                    break
                if len(basicIndex) < n - 1:
                    basicVariable,input=self.swapPivot(input,n,m,ipivot,basicIndex,numOfGoals)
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
            for j in basicIndex:
                x.append(input[j][m-1])
            satisfied.append(True)
            for j in range(len(input[i])):
                current_min = input[i][j]
                if isinstance(input[i][j], sp.Basic):  
                # Replace any symbolic variable with infinity
                    for symbol in input[i][j].free_symbols:
                        current_min = input[i][j].subs(symbol, float('inf'))
                else:
                    # If not a SymPy expression, retain its value
                    current_min = input[i][j]
                if current_min>0:
                    satisfied[i]=False
                    print(input)
                    print(input[i][j])
                    break

            print(z)
        x=[]
        for i in basicIndex:
            x.append(input[i][m-1])
        print("satisfied goals")
        print(satisfied)
        print(input)
        return(
            satisfied,
            x,
            output,
            outputBasicIndex,
            outputPivot
        )
        
    def getZeros(self,input,n):
        output=[]
        for i in range(len(input[n-1])):
            output.append(all(row[i] == 0 for row in input[:n]))
            print(all(row[n] == 0 for row in input[:n]))
        return output

    def dataProcessing(self,data):
        symbols_array = sp.symbols(f'p1:{data["numberOfGoals"]+1}')
        G=[]
        for i in range(data["numberOfGoals"]):
            G.append([])
        for i in range(data["variablesNumber"]):
            for j in range(data["numberOfGoals"]):
                G[j].append(0)
                if data ["unrestrictedSignVariables"][i]==1:
                    G[j].append(0)
        for i in range(data["constraintsNumber"]):
            if data["inequalities"][i]=='≥':
                for j in range(data["numberOfGoals"]):
                    G[j].append(0)
                    if i==data["orderGoals"][j]:
                        G[j].append(-symbols_array[j])
                    else:
                        G[j].append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,-1)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            elif data["inequalities"][i]=='=':
                for j in range(data["numberOfGoals"]):
                    G[j].append(0)
                    if i==data["orderGoals"][j]:
                        G[j].append(-symbols_array[j])
                    else:
                        G[j].append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            else:
                for j in range(data["numberOfGoals"]):
                    G[j].append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
        for j in range(data["numberOfGoals"]):
                G[j].append(0)
        for i in range(data["numberOfGoals"]):
            for j in range(len(G[0])):
                G[i][j] = G[i][j] + symbols_array[i] * data["constraints"][data["orderGoals"][i]][j]
        input=[]
        for g in G:
            input.append(g)
        for constrain in data["constraints"]:
            input.append(constrain)
        input = [[sp.Float(value) if isinstance(value, (int, float)) else value for value in row] for row in input]
        input_array = np.empty((len(input), len(input[1])), dtype=object)

        # Fill the NumPy array with the values
        for i, row in enumerate(input):
            for j, value in enumerate(row):
                input_array[i][j] = value
        maxmize=False
        if data["functionType"]=="Max":
            maxmize=True
        return input_array,maxmize
    
    def getMaxMIN(self,input,m,AllZeros):
        print("min max")
        print(AllZeros)
        maxn=input[0]
        minn=input[0]
        imax=0
        imin=0
        for i in range(m-1):
            if input[i] is None or not AllZeros[i]:
                continue
            
            current_min=input[i]-minn
            if isinstance(current_min, sp.Basic):  
                # Replace any symbolic variable with infinity
                for symbol in current_min.free_symbols:
                    current_min = current_min.subs(symbol, float('inf'))
            else:
                # If not a SymPy expression, retain its value
                current_min = current_min

            current_max=maxn-input[i]
            if isinstance(current_max, sp.Basic):  
                # Replace any symbolic variable with infinity
                for symbol in current_max.free_symbols:
                    current_max = current_max.subs(symbol, float('inf'))
            else:
                # If not a SymPy expression, retain its value
                current_max = current_max
            
            if current_min<0:
                minn=input[i]
                imin=i
            if current_max<0:
                maxn=input[i]
                imax=i 
        print("max num")
        print(maxn)
        return maxn,minn,imax,imin
    
    def getMinRatio(self,input,n,m,ipivot,basicIndex,numberOfGoals):
        z=1
        minRatio=-1
        iMinRatio=-1
        for i in range(numberOfGoals,n):
            if i in basicIndex or input[i][ipivot]==0:
                continue
            ratio = input[i][m-1]/input[i][ipivot]
            current_value=ratio
            if isinstance(ratio, sp.Basic):  
                # Replace any symbolic variable with infinity
                for symbol in ratio.free_symbols:
                    current_value = ratio.subs(symbol, float('inf'))
            else:
                # If not a SymPy expression, retain its value
                current_value = ratio
            
            current_min=ratio-minRatio
            if isinstance(current_min, sp.Basic):  
                # Replace any symbolic variable with infinity
                for symbol in current_min.free_symbols:
                    current_min = current_min.subs(symbol, float('inf'))
            else:
                # If not a SymPy expression, retain its value
                current_min = current_min

            if(current_value<0):
                continue
            if current_min<0 or z==1:
                z =z+1
                minRatio=ratio
                iMinRatio=i
        return iMinRatio
    
    def swapPivot(self,input,n,m,ipivot,basicIndex,numberOfGoals):
        iMinRatio = self.getMinRatio(input,n,m,ipivot,basicIndex,numberOfGoals)
        if iMinRatio==-1:
            return iMinRatio,input
        input[iMinRatio] = input[iMinRatio] /input[iMinRatio][ipivot]
        for i in range(n):
            if i==iMinRatio:
                continue
            multiply = input[i][ipivot]
            input[i] -= multiply*input[iMinRatio]
        return iMinRatio,input

#x=LPSolver()
#y=np.array([[-3,-5,0,0,0,0],[1,0,1,0,0,4],[0,2,0,1,0,12],[3,2,0,0,1,18]])
#z,x1,a,b,c,d=x.Simplex(y,True)
#print(b[1])
data = {
    "method": "gp",
    "variablesNumber": 2,
    "constraintsNumber": 4,
    "functionType": "max",
    "objective": [100, 60],
    "constraints": [[7, 3, 40], [10, 5, 60], [5, 4, 35], [100, 60, 600]],
    "inequalities": ['≥', '≥', '≥', '≤'],
    "unrestrictedSignVariables": [0, 0],
    "numberOfGoals": 3,
    "orderGoals": [0, 1, 2],
}
x=GPSolver()
#print(x.solve(data))
