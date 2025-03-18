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
    #     "numberOfGoals":
    #     "orderGoals":  
    # }

    # Process the data here
    x=LPSolver()
    print(x.solver(data))
            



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