import { useState, useEffect } from 'react'
import './App.css'

function App() {

  const [method, setMethod] = useState('simplex')
  const [variablesNumber, setVariablesNumber] = useState(2)
  const [constraintsNumber, setConstraintsNumber] = useState(2)
  const [functionType, setFunctionType] = useState('Max')


  const methods = ["Standard Simplex", "Big-M", "Two-Phase", "Goal Programming"];
  const constraintTypes = ["≤", "≥", "="];


  const [objective, setObjective] = useState(Array(variablesNumber).fill(""));
  const [constraints, setConstraints] = useState(
    Array(constraintsNumber).fill(Array(variablesNumber + 1).fill(""))
  );
  const [inequalities, setInequalities] = useState(Array(constraintsNumber).fill('≤'));

  useEffect(() => {
    setObjective(Array(variablesNumber).fill(""));
  }, [variablesNumber]);

  useEffect(() => {
    setConstraints(
      Array(constraintsNumber).fill(Array(variablesNumber + 1).fill(""))
    );
    setInequalities(Array(constraintsNumber).fill('≤'));
  }, [constraintsNumber, variablesNumber]);
  
  const handleObjectiveChange = (index, value) => {
    const newObjective = [...objective];
    newObjective[index] = value;
    setObjective(newObjective);
  };

  const handleConstraintChange = (row, col, value) => {
    const newConstraints = [...constraints];
    newConstraints[row] = [...newConstraints[row]];
    newConstraints[row][col] = value;
    setConstraints(newConstraints);
  };

  const solve = () => {
    const data = {
      method,
      variablesNumber,
      constraintsNumber,
      functionType,
      objective,
      constraints,
      inequalities,
    }

    console.log('Solving...')
    console.log(data)
  }

  return (
    <div className="app-div">

      <h2>LP Problem Solver</h2>

      {/* Dropdown options */}
      <div className='dropdowns'>
        <label for="methods">Choose a method:</label>
          <select value={method} onChange={(e) => setMethod(e.target.value)} name="methods" id="methods">
            {methods.map((method) => (
              <option value={method}>{method}</option>
            ))}
          </select>


        <label for="variablesNumber">The number of variables:</label>
          <select value={variablesNumber} onChange={(e) => setVariablesNumber(e.target.value)} name="variablesNumber" id="variablesNumber">
            {[2, 3, 4, 5, 6, 7, 8].map((num) => (
                <option value={num}>{num}</option>
              ))}
          </select>


        <label for="constraintsNumber">The number of constraints:</label>
          <select value={constraintsNumber} onChange={(e) => setConstraintsNumber(e.target.value)} name="constraintsNumber" id="constraintsNumber">
            {[2, 3, 4, 5, 6, 7, 8].map((num) => (
                <option value={num}>{num}</option>
              ))}
          </select>



        <label for="functionType">Select the type of objective function:</label>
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
        {Array.from({ length: constraintsNumber }).map((_, i) => (
          <div key={i} className="inputs">
            {Array.from({ length: variablesNumber }).map((_, j) => (
              <label key={j}>
                
                <input
                  type="number"
                  value={constraints[i][j]}
                  onChange={(e) => handleConstraintChange(i, j, e.target.value)}
                />

                {" "} X{j + 1} {j < variablesNumber - 1 && '+ '}
              </label>
            ))}

            {/* Constraint Type */}
            <select
              value={constraints[i][variablesNumber]}
              onChange={(e) => handleConstraintChange(i, variablesNumber, e.target.value)}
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
              value={constraints[i][variablesNumber + 1]}
              onChange={(e) => handleConstraintChange(i, variablesNumber + 1, e.target.value)}
            />
          </div>
        ))}

      </div>
        
      {/* Solve Button */}
      <button className="solve-button" onClick={solve}>Solve</button>

      {/* Output */}

    </div>
  )
}

export default App
