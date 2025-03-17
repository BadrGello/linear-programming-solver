import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {

  const [method, setMethod] = useState('Simplex')
  const [variablesNumber, setVariablesNumber] = useState(2)
  const [constraintsNumber, setConstraintsNumber] = useState(2)
  const [functionType, setFunctionType] = useState('Max')

  const methods = ["Simplex", "Big-M", "Two-Phase", "Goal Programming"];
  const constraintTypes = ["≤", "≥", "="];

  const [objective, setObjective] = useState(Array(variablesNumber).fill(""));
  const [constraints, setConstraints] = useState(Array(constraintsNumber).fill().map(() => Array(variablesNumber + 1).fill('')));
  const [inequalities, setInequalities] = useState(Array(constraintsNumber).fill('≤'));
  const [unrestrictedSignVariables, setUnrestrictedSignVariables] = useState(Array(variablesNumber).fill(0));

  useEffect(() => {
    setObjective(Array(variablesNumber).fill(""));
    setConstraints(Array(constraintsNumber).fill().map(() => Array(variablesNumber + 1).fill('')));
    setInequalities(Array(constraintsNumber).fill('≤'));
  }, [variablesNumber, constraintsNumber]);

  useEffect(() => {
    if (method === "Simplex"){
      setUnrestrictedSignVariables(Array(variablesNumber).fill(0));
      setInequalities(Array(constraintsNumber).fill('≤'));
    }
  }, [method]);

  const handleObjectiveChange = (index, value) => {
    const newObjective = [...objective];
    newObjective[index] = value;
    setObjective(newObjective);
  };

  const handleConstraintChange = (row, col, value) => {
    const newConstraints = [...constraints];
    newConstraints[row][col] = value;
    setConstraints(newConstraints);
  };

  const handleInequalityChange = (index, value) => {
    const newInequalities = [...inequalities];
    newInequalities[index] = value;
    setInequalities(newInequalities);
  };

  const handleRowChange = (e) => {
    const newRows = parseInt(e.target.value);
    setConstraintsNumber(newRows);
    setConstraints(Array(newRows).fill().map(() => Array(variablesNumber + 1).fill('')));
    setInequalities(Array(newRows).fill('≤'));
  };

  const handleColChange = (e) => {
    const newCols = parseInt(e.target.value);
    setVariablesNumber(newCols);
    setConstraints(Array(constraintsNumber).fill().map(() => Array(newCols + 1).fill('')));
    setObjective(Array(newCols).fill(''));
    setUnrestrictedSignVariables(Array(newCols).fill(0))
  };

  const handleURS = (i) => {
    const newURS = [...unrestrictedSignVariables];
    newURS[i] = !newURS[i];
    setUnrestrictedSignVariables(newURS);
  }

  const solve = async () => {
    const data = {
      method,
      variablesNumber,
      constraintsNumber,
      functionType,
      objective: objective.map(val => val === '' ? 0 : parseInt(val)),
      constraints: constraints.map(row => row.map(val => val === '' ? 0 : parseInt(val))),
      inequalities,
      unrestrictedSignVariables,
    }

    console.log('Solving...')
    console.log(data)

    try {
      const response = await axios.post('http://localhost:8000/solve', data);
      console.log('Response from server:', response.data);
      // Handle the response data as needed
    } catch (error) {
      console.error('Error sending data to server:', error);
    }
  }

  return (
    <div className="app-div">

      <h2>LP Problem Solver</h2>

      {/* Dropdown options */}
      <div className='dropdowns'>
        <label className="methods">Choose a method:</label>
        <select value={method} onChange={(e) => setMethod(e.target.value)} name="methods" id="methods">
          {methods.map((method) => (
            <option value={method}>{method}</option>
          ))}
        </select>

        <label className="variablesNumber">The number of variables:</label>
        <select value={variablesNumber} onChange={handleColChange} name="variablesNumber" id="variablesNumber">
          {[2, 3, 4, 5, 6].map((num) => (
            <option value={num}>{num}</option>
          ))}
        </select>

        <label className="constraintsNumber">The number of constraints:</label>
        <select value={constraintsNumber} onChange={handleRowChange} name="constraintsNumber" id="constraintsNumber">
          {[2, 3, 4, 5, 6, 7, 8].map((num) => (
            <option value={num}>{num}</option>
          ))}
        </select>

        <label className="functionType">Select the type of objective function:</label>
        <select value={functionType} onChange={(e) => setFunctionType(e.target.value)} name="functionType" id="functionType">
          {["Max", "Min"].map((word) => (
            <option value={word}>{word}</option>
          ))}
        </select>
      </div>

      {/* Objective Function Section */}
      <div className='objective-function'>
        <h3>Objective Function:</h3>
        <div className="objective-function-inputs">
          {functionType} Z =  {" "}
          {Array.from({ length: variablesNumber }).map((_, i) => (
            <label key={i}>
              <input
                type="number"
                value={objective[i]}
                onChange={(e) => handleObjectiveChange(i, e.target.value)}
              />
              {" "} X{i + 1} {i < variablesNumber - 1 && '+ '}
            </label>
          ))}
        </div>
      </div>
      
      {/* Constraints Section */}
      <div className='constraints'>
        <h3>Constraints:</h3>
        {constraints.map((row, i) => (
          <div key={i} className="inputs">
            {row.slice(0, variablesNumber).map((cell, j) => (
              <label key={j}>
                <input
                  type="number"
                  value={cell}
                  onChange={(e) => handleConstraintChange(i, j, e.target.value)}
                />
                {" "} X{j + 1} {j < variablesNumber - 1 && '+ '}
              </label>
            ))}

            {/* Inequality */}
            <select
              value={inequalities[i]}
              onChange={(e) => handleInequalityChange(i, e.target.value)}
              disabled={method === "Simplex"}
            >
              {constraintTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>

            {/* RHS Value */}
            <input
              type="number"
              placeholder="RHS"
              value={row[variablesNumber]}
              onChange={(e) => handleConstraintChange(i, variablesNumber, e.target.value)}
            />
          </div>
        ))}
      </div>

      {/* Unrestricted Sign Variables Checkboxes*/}
      <div className='unrestricted-variables'>
        <h3>Unrestricted Sign Variables</h3>
        {unrestrictedSignVariables.map((value, i) => (
          <label key={i} style={{ marginRight: '10px' }}>
            <input
              type='checkbox'
              checked={value}
              onChange={() => handleURS(i)}
              disabled={method === "Simplex"}
            />
            X{i+1}
          </label>
        ))} 
      </div>  
      
      {/* For goal programming, goal values and priority levels */}


      {/* Solve Button */}
      <button className="solve-button" onClick={solve}>Solve</button>

      {/* Output */}
      {/* • The optimal solution (values of decision variables)
      • The optimal objective function value
      • Status of the problem (optimal, infeasible)
      • For goal programming, the satisfaction of each goal
      • The Tables used for the solution at each step in a readable trackable format, for
      example: in a file. */}



    </div>
  )
}

export default App