from flask import Flask, request, jsonify
from flask_cors import CORS

from solver import LPSolver
import numpy as np

app = Flask(__name__)
CORS(app)  # Enable CORS to allow requests from your React app
      

@app.route('/solve', methods=['POST'])
def solve():
    data = request.get_json()
    # Data should contain the following
    # data = {
    #     "method": 
    #     "variablesNumber": 
    #     "constraintsNumber":
    #     "functionType": 
    #     "objective":
    #     "constraints":
    #     "inequalities":
    #     "unrestrictedSignVariables":
    # }

    # Process the data here
    if data["method"]=="simplex":
        for i in range(data["variablesNumber"]):
            data["objective"][i] *=(-1)
        for i in range(data["constraintsNumber"]+1):
            data["objective"].append(0)
        for i in range(data["constraintsNumber"]):
            for j in range(data["constraintsNumber"]):
                if j==i:
                    data["constraints"][i].insert(len(data["constraints"][i])-1,1)
                else:
                    data["constraints"][i].insert(len(data["constraints"][i])-1,0)
        maxmize=False
        if data["functionType"]=="Max":
            maxmize=True
        input=[]
        input.append(data["objective"])
        for i in range(data["constraintsNumber"]):
            input.append(data["constraints"][i])
        input = [[float(value) for value in row] for row in input]
        input=np.array(input)
        x=LPSolver()
        x.Simplex(input,maxmize)
            



    # Result to send to frontend
    result = {
        "message": "Hello from backend",
        "z": 120,
        "x": [3, 7, 0],
        "slack": [0, 10],
    }

    result = jsonify(result)
    return result

if __name__ == '__main__':
    app.run(debug=True, port=8000)