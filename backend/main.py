from flask import Flask, request, jsonify
from flask_cors import CORS

from solver import LPSolver, GPSolver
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
    #     "numberOfGoals":
    #     "orderGoals":  
    # }

    # Process the data here
    result = None
    if (data["method"] == "Goal Programming"):
        x = GPSolver() 
        result = x.solve(data)
    else: 
        x = LPSolver()
        result = x.solver(data)

    
    # print(result)
    result["output"] = [arr.tolist() for arr in result["output"]]
    print(result)
    print(type(result["output"][0][1][1]))    
    result = jsonify(result)
    return result

if __name__ == '__main__':
    app.run(debug=True, port=8000)