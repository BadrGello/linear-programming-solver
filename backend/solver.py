import sympy as sp
import numpy as np
#output 
#{
#   "z":                                    (value of the optimal solution)
#   "x":                                    (values of basic variables (index 0 the value of first basic variable) any other variable is nonBasic should be = 0 )
#   "optimal":                              (true or false false = infeasible)
#   "output":                               (3d array every index is the table of a step)
#   "outputBasicvariables":                 (2d array every index array of variables in the columns)
#   "outputVariables":                      (2d array every index array of variables in the row)
#
#}
#for GP the same output but there is no optimal and "satisfied" instead of z "satisfied" array of the condition of every goal (true or false)
class LPSolver:
    def __init__(self):
        self.M=sp.symbols('m')
    
    def solver(self,data):
        if data["method"]=="Simplex":
            input,maxmize,variables,columnVariables,slackVariables=self.simplexData(data)
            return self.Simplex(input,maxmize,variables,columnVariables,slackVariables)
        elif data["method"]=="Big-M":
            input,maxmize,artificialVariables,variables,columnVariables,slackVariables=self.BigMData(data)
            return self.BigM(input,maxmize,artificialVariables,variables,columnVariables,slackVariables)
        elif  data["method"]=="Two-Phase":
            input,maxmize,artificialVariables,variables,columnVariables,slackVariables=self.twoPhaseData(data)
            return self.twoPhase(input,maxmize,artificialVariables,data,variables,columnVariables,slackVariables)

    def twoPhaseData(self,data):
        artificialVariables=[]
        lostObjective =[]
        variables=[]
        columnVariables=[]
        columnVariables.append("z")
        numOfUnresricted=0
        slackVariables=[]
        for i in range(data["variablesNumber"]):
            lostObjective.append(0)
            variables.append(f"x{i+1}")
            if data ["unrestrictedSignVariables"][i]==1:
                lostObjective.append(0)
                variables.append(f"x{i+1}(n)")
                for j in range(data["constraintsNumber"]):
                    data["constraints"][j].insert(i+1+numOfUnresricted,data["constraints"][j][i+numOfUnresricted] *(-1))
                numOfUnresricted +=1
        for i in range(data["constraintsNumber"]):
            slackVariable=[]
            for j in range(data["variablesNumber"]):
                if data ["unrestrictedSignVariables"][j]==1:
                    slackVariable.append(f"{-data["constraints"][i][j]}x{j+1}(n)")    
            if data["inequalities"][i]=='≥':
                lostObjective.append(0)
                lostObjective.append(-1)
                variables.append(f"s{i+1}")
                variables.append(f"a{i+1}")
                slackVariable.append(f"-s{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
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
                variables.append(f"a{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
            else:
                lostObjective.append(0)
                variables.append(f"s{i+1}")
                slackVariable.append(f"s{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"s{i+1}")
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
        return input,maxmize,artificialVariables,variables,columnVariables,slackVariables

    def BigMData(self,data):
        print(data)
        artificialVariables=[]
        columnVariables=[]
        numOfUnresricted=0
        variables=[]
        slackVariables=[]
        columnVariables.append("z")

        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
            variables.append(f"x{i+1}")
        for i in range(data["variablesNumber"]):
            if data ["unrestrictedSignVariables"][i]==1:
                data["objective"].insert(i+1+numOfUnresricted,data["objective"][i+numOfUnresricted] *(-1))
                variables.insert(i+1+numOfUnresricted,f"x{i+1}(n)")
                for j in range(data["constraintsNumber"]):
                    data["constraints"][j].insert(i+1+numOfUnresricted,data["constraints"][j][i+numOfUnresricted] *(-1))
                numOfUnresricted +=1
        for i in range(data["constraintsNumber"]):
            slackVariable=[]
            for j in range(data["variablesNumber"]):
                if data ["unrestrictedSignVariables"][j]==1:
                    slackVariable.append(f"{-data["constraints"][i][j]}x{j+1}(n)")    
            if data["inequalities"][i]=='≥':
                variables.append(f"s{i+1}")
                variables.append(f"a{i+1}")
                slackVariable.append(f"-s{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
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
                variables.append(f"a{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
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
                variables.append(f"s{i+1}")
                slackVariable.append(f"s{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"s{i+1}")
                data["objective"].append(0)
                for j in range(data["constraintsNumber"]):
                    if j==i:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                    else:
                        data["constraints"][j].insert(len(data["constraints"][j])-1,0)
        data["objective"].append(0)
        print("this is ")
        print(data["objective"])
        print(artificialVariables)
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
        input = [[sp.Float(round(value, 3)) if isinstance(value, (int, float)) else value for value in row] for row in input]
        input_array = np.empty((len(input), len(input[1])), dtype=object)

        # Fill the NumPy array with the values
        for i, row in enumerate(input):
            for j, value in enumerate(row):
                input_array[i][j] = value
        return input_array,maxmize,artificialVariables,variables,columnVariables,slackVariables


    def simplexData(self,data):
        variables=[]
        columnVariables=[]
        slackVariables=[]
        columnVariables.append("z")
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
            variables.append(f"x{i+1}")
        for i in range(data["constraintsNumber"]+1):
            data["objective"].append(0)
        for i in range(data["constraintsNumber"]):
            slackVariable=[]
            variables.append(f"s{i+1}")
            slackVariable.append(f"s{i+1}")
            slackVariables.append(slackVariable)
            columnVariables.append(f"s{i+1}")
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
        return input,maxmize,variables,columnVariables,slackVariables

    def secondPhaseData(self,input,data,variables,columnVariables):
        print(data)
        newVariables=[]
        numOfUnresricted=0
        artificialVariables=[]
        for i in range(data["variablesNumber"]):
            data["objective"][i+numOfUnresricted] *=(-1)
            if data ["unrestrictedSignVariables"][i]==1:
                data["objective"].insert(i+1+numOfUnresricted,data["objective"][i+numOfUnresricted] *(-1))
                numOfUnresricted +=1
            print(data["objective"])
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
        for i in range(1,len(columnVariables)):
            j=variables.index(columnVariables[i])
            input[0]=input[0]-input[0][j]*input[i]
            
        input_array=[]
        for j, row in enumerate(input):
            array=[]
            k=0
            for i in range(len(row)):
                if i in artificialVariables:
                    continue
                array.append(row[i])
                if j==0 and not i==len(row)-1:
                    newVariables.append(variables[i])
    
            input_array.append(array.copy())
        input_array = [[float(value) for value in row] for row in input_array]
        input_array=np.array(input_array)
        print(input_array)
        return input_array,newVariables

    def twoPhase(self,input,maxmize,artificialVariables,data,variables,columnVariables,slackVariables):
        firstPhaseData=self.Simplex(input,False,variables,columnVariables,slackVariables)
        for string in firstPhaseData["outputBasicVariables"][len(firstPhaseData["outputBasicVariables"])-1]:
            if 'a' in string:
                firstPhaseData["optimal"]=False
                break
            else :
                continue
        if firstPhaseData["optimal"]:
            secondPhaseInput,variables=self.secondPhaseData(firstPhaseData["output"][len(firstPhaseData["output"])-1],data,firstPhaseData["outputVariables"][len(firstPhaseData["outputVariables"])-1],firstPhaseData["outputBasicVariables"][len(firstPhaseData["outputBasicVariables"])-1])
            secondPhaseData= self.Simplex(secondPhaseInput,maxmize,variables,firstPhaseData["outputBasicVariables"][len(firstPhaseData["outputBasicVariables"])-1],slackVariables)
            output=[]
            outputBasicVariables=[]
            outputVariables=[]
            for i in range(len(firstPhaseData["output"])):
                output.append(firstPhaseData["output"][i])
                outputBasicVariables.append(firstPhaseData["outputBasicVariables"][i])
                outputVariables.append(firstPhaseData["outputVariables"][i])
            for i in range(len(secondPhaseData["output"])):
                output.append(secondPhaseData["output"][i])
                outputBasicVariables.append(secondPhaseData["outputBasicVariables"][i])
                outputVariables.append(secondPhaseData["outputVariables"][i])

            return{
                "z":secondPhaseData["z"] ,
                "x": secondPhaseData["x"]  ,
                "optimal": secondPhaseData["optimal"] ,
                "output":output ,
                "outputBasicVariables":outputBasicVariables ,
                "outputVariables":outputVariables ,
                "slackVariables":slackVariables
            }
        else :
            return firstPhaseData

    def BigM(self,input,maxmize,artificialVariables,variables,columnVariables,slackVariables):
        outputData=self.Simplex(input,maxmize,variables,columnVariables,slackVariables)
        outputData["output"] = [
                np.array([[f"{elem:.3f}" if isinstance(elem, sp.Float) else str(elem) for elem in row] for row in matrix]) 
                for matrix in outputData["output"]
            ]
        outputData["x"]=[float(elem) for elem in outputData["x"] if isinstance(elem, sp.Float)]
        if isinstance(outputData["z"], sp.Float):
            outputData["z"]=float(outputData["z"])
        else :
            coeff = outputData["z"].coeff(self.M)
            if abs(coeff)>1e-10:
                print(f"here{coeff}")
                print(outputData["z"])
                outputData["z"]=str(outputData["z"])
            else:
                outputData["z"]=outputData["z"]-coeff*self.M
                outputData["z"]=float(outputData["z"])
        for string in outputData["outputBasicVariables"][len(outputData["outputBasicVariables"])-1]:
            if 'a' in string:
                outputData["optimal"]=False
                break
            else :
                continue
        return outputData

    def Simplex(self,input,maxmize,variables,columnVariables,slackVariables):
        n=input.shape[0]
        m=input.shape[1]
        basicIndex=[]
        pivotsIndex=[]
        output=[]
        outputBasicIndex=[]
        outputPivot=[]
        optimal=False
        output.append(input.copy())
        outputBasicIndex.append([])
        outputPivot.append([])
        while(True):
            maxn,minn,imax,imin=self.getMaxMIN(input[0],m)
            pivot=0
            ipivot=0
            if(maxmize):
                pivot=minn
                ipivot=imin
                if isinstance(pivot, sp.Basic):  # Check if pivot is a SymPy expression
                    pivot = pivot.subs(self.M, float('inf')) if pivot.has(self.M) else pivot
                if isinstance(pivot,sp.Float):
                    pivot = sp.Float(round(pivot, 3))
                
                if pivot>=0:
                    optimal=True
                    break

            else:
                pivot=maxn
                ipivot=imax
                if isinstance(pivot, sp.Basic):  # Check if pivot is a SymPy expression
                    pivot = pivot.subs(self.M, float('inf')) if pivot.has(self.M) else pivot
                if isinstance(pivot,sp.Float):
                    pivot = sp.Float(round(pivot, 3))
                print(f"max{pivot}")
                print(pivot<=0)
                if pivot<=0:
                    print("hello")
                    optimal=True
                    break
            
            basicVariable,input=self.swapPivot(input,n,m,ipivot,basicIndex)
            if basicVariable==-1:
                break
            basicIndex.append(basicVariable)
            pivotsIndex.append(ipivot)
            output.append(input.copy())
            outputBasicIndex.append(basicIndex.copy())
            outputPivot.append(pivotsIndex.copy())

        z=input[0][m-1]
        x=[]
        outputVariables=[]
        outputBasicVariables=[]
        for i in range(len(output)):
            outputVariables.append(variables.copy())
            newBasicVariable=columnVariables.copy()
            for j in range(len(outputBasicIndex[i])):
                newBasicVariable[outputBasicIndex[i][j]]=variables[outputPivot[i][j]]
            outputBasicVariables.append(newBasicVariable.copy())

        for i in range(1,n):
            x.append(input[i][m-1])
        print("slackVariables")
        print(slackVariables)
        return{
                "z":z ,
                "x": x  ,
                "optimal":optimal ,
                "output":output ,
                "outputBasicVariables":outputBasicVariables ,
                "outputVariables":outputVariables ,
                "slackVariables":slackVariables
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
        if isinstance(maxn, sp.Basic):
            coeff = maxn.coeff(self.M)
            if abs(coeff)<1e-10:
                maxn=maxn-coeff*self.M
        if isinstance(minn, sp.Basic):
            coeff = minn.coeff(self.M)
            if abs(coeff)<1e-10:
                minn=minn-coeff*self.M
        print(f"this is max{maxn}") 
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
        print(basicIndex)
        z=1
        minRatio=-1
        iMinRatio=-1
        for i in range(1,n):
            if abs(input[i][ipivot])<=1e-10:
                continue
            
            ratio = input[i][m-1]/input[i][ipivot]

            if isinstance(ratio, sp.Basic):  # Check if input[i] is a SymPy expression
                current_value = ratio.subs(self.M, float('inf')) if ratio.has(self.M) else ratio
            else:
                current_value = ratio
            
            if current_value==0 and input[i][ipivot]<0:
                continue
            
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
        input,maxmize,variables,columnVariables,slackVariables=self.dataProcessing(data)

        numOfGoals=data["numberOfGoals"]
        satisfied=[]
        n=input.shape[0]
        m=input.shape[1]
        basicIndex=[]
        pivotsIndex=[]
        output=[]
        outputBasicIndex=[]
        outputPivot=[]
        outputVariables=[]
        outputBasicVariables=[]
        optimal=True
        output.append(input.copy())
        outputBasicIndex.append([])
        outputPivot.append([])
        for i in range(numOfGoals):
            while(True):
                maxn,minn,imax,imin=self.getMaxMIN(input[i],m,self.getZeros(input,i,data,satisfied))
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
                
                basicVariable,input=self.swapPivot(input,n,m,ipivot,basicIndex,numOfGoals)
                if basicVariable==-1:
                    break
                input=self.removeRoundingErrors(input)
                basicIndex.append(basicVariable)
                pivotsIndex.append(ipivot)
                output.append(input.copy())
                outputBasicIndex.append(basicIndex.copy())
                outputPivot.append(pivotsIndex.copy())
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
                    break

        x=[]
        z=[]
        for i in range(len(output)):
            outputVariables.append(variables.copy())
            newBasicVariable=columnVariables.copy()
            for j in range(len(outputBasicIndex[i])):
                newBasicVariable[outputBasicIndex[i][j]]=variables[outputPivot[i][j]]
            outputBasicVariables.append(newBasicVariable.copy())
        for i in range(numOfGoals,n):
            x.append(input[i][m-1])
        for i in range(numOfGoals):
            z.append(input[i][m-1])
        output = [
                np.array([[f"{elem:.3f}" if isinstance(elem, sp.Float) else str(elem) for elem in row] for row in matrix]) 
                for matrix in output
            ]
        x=[float(elem) for elem in x]
        z=[str(elem) for elem in z]
        print(f"z:{z}")
        return{
            "z":z,
            "satisfied":satisfied,
            "x":x,
            "optimal":optimal,
            "output":output,
            "outputBasicVariables":outputBasicVariables,
            "outputVariables":outputVariables,
            "slackVariables":slackVariables
        }
        
    # Turns leftovers like 1e-16 or 1e-16*p2 into 0, so they don't count as an unmet goal
    def removeRoundingErrors(self,input):
        def clean(value):
            if isinstance(value, sp.Basic):
                return sp.Add(*[term for term in sp.Add.make_args(sp.expand(value)) if abs(term.as_coeff_Mul()[0])>1e-9])
            return 0 if abs(value)<1e-9 else value
        return np.array([[clean(value) for value in row] for row in input], dtype=object)

    def getZeros(self,input,n,data,satisfied):
        output=[]
        for i in range(len(input[n-1])):
            output.append(all( input[j][i] == 0 or ( data["orderOfP"][j]==data["orderOfP"][n] and not satisfied[j] ) for j in range(n)))
        return output

    def dataProcessing(self,data):
        symbols_array =  [sp.symbols(f'p{num}') for num in data["orderOfP"]]
        G=[]
        variables=[]
        columnVariables=[]
        slackVariables=[]
        numOfUnresricted=0
        for i in range(data["numberOfGoals"]):
            G.append([])
            columnVariables.append(f"z{i+1}")
        for i in range(data["variablesNumber"]):
            variables.append(f"x{i+1}")
            if data ["unrestrictedSignVariables"][i]==1:
                variables.append(f"x{i+1}(n)")
                for j in range(data["constraintsNumber"]):
                    data["constraints"][j].insert(i+1+numOfUnresricted,data["constraints"][j][i+numOfUnresricted] *(-1))
                    numOfUnresricted +=1
            for j in range(data["numberOfGoals"]):
                G[j].append(0)
                if data ["unrestrictedSignVariables"][i]==1:
                    G[j].append(0)
        for i in range(data["constraintsNumber"]):
            slackVariable=[]
            for j in range(data["variablesNumber"]):
                if data ["unrestrictedSignVariables"][j]==1:
                    slackVariable.append(f"{-data["constraints"][i][j]}x{j+1}(n)")    
            if data["inequalities"][i]=='≥':
                variables.append(f"s{i+1}")
                variables.append(f"a{i+1}")
                slackVariable.append(f"-s{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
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
                variables.append(f"a{i+1}")
                slackVariable.append(f"a{i+1}")
                slackVariables.append(slackVariable)
                columnVariables.append(f"a{i+1}")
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
                variables.append(f"s{i+1}")
                slackVariable.append(f"s{i+1}")
                
                if i in data["orderGoals"]:
                    variables.append(f"a{i+1}")
                    slackVariable.append(f"-a{i+1}")
                    columnVariables.append(f"a{i+1}")
                else:
                    columnVariables.append(f"s{i+1}")
                slackVariables.append(slackVariable)
                for j in range(data["numberOfGoals"]):
                    G[j].append(0)
                    if i in data["orderGoals"]:
                        if i==data["orderGoals"][j]:
                            G[j].append(-symbols_array[j])
                        else:
                            G[j].append(0)
                if i in data["orderGoals"]:
                    for j in range(data["constraintsNumber"]):
                        if j==i:
                            data["constraints"][j].insert(len(data["constraints"][j])-1,1)
                            data["constraints"][j].insert(len(data["constraints"][j])-1,-1)
                        else:
                            data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                            data["constraints"][j].insert(len(data["constraints"][j])-1,0)
                else:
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
        return input_array,maxmize,variables,columnVariables,slackVariables
    
    def getMaxMIN(self,input,m,AllZeros):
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
        for expr in [maxn, minn]:
            if isinstance(expr, sp.Basic):
                for sym in expr.atoms(sp.Symbol): 
                    coeff = expr.coeff(sym)  
                    if abs(coeff) < 1e-10:  
                        expr -= coeff * sym
        return maxn,minn,imax,imin
    
    def getMinRatio(self,input,n,m,ipivot,basicIndex,numberOfGoals):
        z=1
        minRatio=-1
        iMinRatio=-1
        for i in range(numberOfGoals,n):
            if  abs(input[i][ipivot])<1e-10:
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
            
            if current_value==0 and input[i][ipivot]<0:
                continue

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
# data = {
#      "method": "gp",
#      "variablesNumber": 2,
#      "constraintsNumber": 4,
#      "functionType": "max",
#      "objective": [100, 60],
#      "constraints": [[7, 3, 40], [10, 5, 60], [5, 4, 35], [100, 60, 600]],
#      "inequalities": ['≥', '≥', '≥', '≤'],
#      "unrestrictedSignVariables": [0, 0],
#      "numberOfGoals": 3,
#      "orderGoals": [0, 1, 2],
#      "orderOfP":[1,2,2]
#  }
# x=GPSolver()
# print(x.solve(data))
