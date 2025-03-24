import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {

  const [method, setMethod] = useState('Simplex')
  const [variablesNumber, setVariablesNumber] = useState(2)
  const [constraintsNumber, setConstraintsNumber] = useState(2)
  const [functionType, setFunctionType] = useState('Max')
  const [showOutput, setShowOutput] = useState(false);
  const [output, setOutput] = useState(null);
  

  const methods = ["Simplex", "Big-M", "Two-Phase", "Goal Programming"];
  const constraintTypes = ["≤", "≥", "="];

  const [objective, setObjective] = useState(Array(variablesNumber).fill(""));
  const [constraints, setConstraints] = useState(Array(constraintsNumber).fill().map(() => Array(variablesNumber + 1).fill('')));
  const [inequalities, setInequalities] = useState(Array(constraintsNumber).fill('≤'));
  const [unrestrictedSignVariables, setUnrestrictedSignVariables] = useState(Array(variablesNumber).fill(0));
  const [priorityLevels, setPriorityLevels] = useState(Array(constraintsNumber).fill("Constraint"));
  const [possiblePriorityLevels, setPossiblePriorityLevels] = useState(Array(constraintsNumber).fill("Constraint"));

  useEffect(() => {
    setObjective(Array(variablesNumber).fill(""));
    setConstraints(Array(constraintsNumber).fill().map(() => Array(variablesNumber + 1).fill('')));
    setInequalities(Array(constraintsNumber).fill('≤'));
    setPriorityLevels(Array(constraintsNumber).fill("Constraint"));
    handlePossiblePriorityLevels();
  }, [variablesNumber, constraintsNumber]);

  useEffect(() => {
    if (method === "Simplex"){
      setUnrestrictedSignVariables(Array(variablesNumber).fill(0));
      setInequalities(Array(constraintsNumber).fill('≤'));
    }
  }, [method]);

  // useEffect(() => {
  //   if (output) {
  //     handleURSOutput();
  //   }
  // }, [output]);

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

  // Generates ["Constraint", "P1", "P2", "P3", ....]
  const handlePossiblePriorityLevels = () => {
    const newPossiblePriorityLevels = ["Constraint", ...Array.from({ length: constraintsNumber }, (_, i) => "P" + (i + 1))];
    setPossiblePriorityLevels(newPossiblePriorityLevels);
  };

  // Handles a change in priority in a single goal
  const handlePriorityChange = (index, value) => {
    const newPriorityLevels = [...priorityLevels];
    newPriorityLevels[index] = value;
    setPriorityLevels(newPriorityLevels);
  };

  const handleRowChange = (e) => {
    const newRows = parseFloat(e.target.value);
    setConstraintsNumber(newRows);
    setConstraints(Array(newRows).fill().map(() => Array(variablesNumber + 1).fill('')));
    setInequalities(Array(newRows).fill('≤'));
  };

  const handleColChange = (e) => {
    const newCols = parseFloat(e.target.value);
    setVariablesNumber(newCols);
    setConstraints(Array(constraintsNumber).fill().map(() => Array(newCols + 1).fill('')));
    setObjective(Array(newCols).fill(''));
    setUnrestrictedSignVariables(Array(newCols).fill(0))
    setPriorityLevels(Array(constraintsNumber).fill("Constraint"));
    handlePossiblePriorityLevels();
  };

  const handleURS = (i) => {
    const newURS = [...unrestrictedSignVariables];
    newURS[i] = !newURS[i];
    setUnrestrictedSignVariables(newURS);
  }

  const handleHelpButton = () => {
    alert("Pick a priority level for a constraint to be a goal.\nP1>P2>....")

  }

  const createOrderGoals = (priorityLevels) => {
    // Filter out the priorities and sort them in ascending order
    const priorities = priorityLevels.filter(level => level.startsWith('P')).sort((a, b) => {
      const numA = parseFloat(a.slice(1));
      const numB = parseFloat(b.slice(1));
      return numA - numB; // Sort in ascending order
    });
  
    // Map the sorted priorities to their indices in the original array
    return priorities.map(priority => priorityLevels.indexOf(priority));
  };
  
  const handleURSOutput = () => {
    const lastIterationVariables = output.outputBasicVariables[output.outputBasicVariables.length - 1];
  
    // Update x values for variables ending with "-"
    lastIterationVariables.forEach((varName, idx) => {
      if (varName.endsWith('-')) {
        if (typeof output.x[idx] === 'string') {
          output.x[idx] = output.x[idx].replace(/(-?\d*\.?\d+(?:e[+-]?\d+)?)\*(\w+)/, (match, number, variable) => {
            const roundedNumber = Number(number).toFixed(5).replace(/\.?0+$/, '');
            return `${roundedNumber === '0' || roundedNumber === '-0' ? '0' : '-' + Math.abs(Number(roundedNumber)).toFixed(5).replace(/\.?0+$/, '')}*${variable}`;
          });
        } else {
          output.x[idx] = '-' + Math.abs(Number(output.x[idx])).toFixed(5).replace(/\.?0+$/, '');
        }
      }
    });
  
    // Remove "-" from variable names in outputBasicVariables
    output.outputBasicVariables[output.outputBasicVariables.length - 1] = lastIterationVariables.map(varName => varName.endsWith('-') ? varName.slice(0, -1) : varName);
  };
  
  const solve = async () => {

    // priorityLevels = ["Constraint", "P2", "P1", "P3", "Constraint"]
    // orderGoals = [2, 1, 3]

    const data = {
      method,
      variablesNumber,
      constraintsNumber,
      functionType,
      objective: objective.map(val => val === '' ? 0 : parseFloat(val)),
      constraints: constraints.map(row => row.map(val => val === '' ? 0 : parseFloat(val))),
      inequalities,
      unrestrictedSignVariables,
      numberOfGoals: priorityLevels.length - priorityLevels.filter(level => level === "Constraint").length,
      orderGoals: createOrderGoals(priorityLevels),
      orderOfP: priorityLevels.filter(level => level.startsWith('P')).map(priority => parseFloat(priority.slice(1)))

    }

    console.log('Solving...')
    console.log(data)

    try {
      const response = await axios.post('http://localhost:8000/solve', data);
      console.log('Response from server:', response.data);
      // Handle the response data as needed
      if (method === "Goal Programming"){
        response.data["x"].unshift(...response.data["z"]); //Insert z to start of x
      }
      setOutput(response.data);
      // useEffect(() => {
      //   if (output) {
      //     handleURSOutput();
      //   }
      // }, [output]);
      console.log('Output:', output);
      setShowOutput(true);

      // "optimal": true or false
      // "output": [[iteration 1 matrix], [iteration 2 matrix], ...]
      // "outputBasicVariables": [[iteration 1 Basic column], ...App.]
      // "outputVariables"[0]: First Row names (all variables names)
      // "x": solution, get variables names from outputBasicVariables[-1]
      // "z": z
      // "satisfied": 

    } catch (error) {
      console.error('Error sending data to server:', error);
      alert("Error sending data to server");
      setShowOutput(false);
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
          {[1, 2, 3, 4, 5, 6, 7, 8].map((num) => (
            <option value={num}>{num}</option>
          ))}
        </select>

        {method != "Goal Programming" && <><label className="functionType">Select the type of objective function:</label>
        <select value={functionType} onChange={(e) => setFunctionType(e.target.value)} name="functionType" id="functionType">
          {["Max", "Min"].map((word) => (
            <option value={word}>{word}</option>
          ))}
        </select>
        </>}
      </div>

      {/* Objective Function Section */}
      {method != "Goal Programming" && <div className='objective-function'>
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
      </div>}
      
      {/* Constraints Section */}
      <div className='constraints'>
        <h3>Constraints{method === "Goal Programming" && " / Goals"}:</h3>
        {method === "Goal Programming" &&
        <button
          className='help-button'
          onClick={handleHelpButton}
        >
          Help
        </button>}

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

            {/* For goal programming, goal values and priority levels */}
            {method === "Goal Programming" && <select value={priorityLevels[i]} onChange={(e) => handlePriorityChange(i, e.target.value)} name="priority-levels" id="priority-levels">
              {possiblePriorityLevels.map((p) => (
                <option value={p}>{p}</option>
              ))}
            </select>}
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
      

      {/* Solve Button */}
      <button className="solve-button" onClick={solve}>Solve</button>

      {/* Output */}
      {/* • The optimal solution (values of decision variables)
      • The optimal objective function value
      • Status of the problem (optimal, infeasible)
      • For goal programming, the satisfaction of each goal
      • The Tables used for the solution at each step in a readable trackable format, for
      example: in a file. */}


      {/* 
      // "optimal": true or false - Display "Optimal Solution Found" or "No Optimal Solution"
      // "output": [[iteration 1 matrix], [iteration 2 matrix], ...] - Use this for iteration tables
      // "outputBasicVariables": [[iteration 1 Basic column], ...] - Use this to show the basic variables per iteration
      // "outputVariables"[0]: First Row names (all variables names) - Column names for the iteration tables
      // "x": solution, get variables names from outputBasicVariables[-1] - Display decision variables from the final basic variables
      // "z": z - The value of the objective function
      */}

      {showOutput && (
        <div className="output">
          <h2>Optimal Solution</h2>
          {output && (
            <div>
              <p><strong>Problem Status:</strong> {output.optimal ? "Optimal Solution Found" : "No Optimal Solution"}</p>
              
              <strong>Constraints{method === "Goal Programming" && " / Goals"}</strong>
                {constraints.map((row, i) => (
                  <div key={i} className="inputs">
                    {row.slice(0, variablesNumber).map((cell, j) => {
                      // Skip if the coefficient is 0
                      if (Number(cell) === 0) return null;

                      // Check if it's the first displayed variable
                      const isFirst = row.slice(0, j).every(v => Number(v) === 0);

                      return (
                        <label key={j}>
                          {/* No '+' for the first displayed variable */}
                          {!isFirst && Number(cell) > 0 && ' + '}
                          {Number(cell) < 0 && ' '}
                          {Number(cell).toFixed(5).replace(/\.?0+$/, '')}
                          x<sub>{j + 1}</sub>
                          {/* x{j + 1} */}
                        </label>
                      );
                    })}
                    {output.slackVariables[i] && output.slackVariables[i].map((slackVar, k) => {

                      if (slackVar.startsWith('0')) return null;
                      if (slackVar.startsWith('1')) {
                        slackVar = slackVar.slice(1);
                      }

                      // Use a regular expression to split the string into symbol and number
                      const match = slackVar.match(/^([+-]?)([a-zA-Z]+)(\d+)?(.*)$/);
                      
                      if (!match) return null;

                      const [, sign, symbol, number, rest] = match;

                      return (
                          <label key={`slack-${k}`}>
                              {sign === '-' ? '- ' : ' + '}
                              {symbol}
                              {number && <sub>{number}</sub>}
                              {rest}
                          </label> 
                      )
                    })}
                    {' = '}
                    {row[variablesNumber]}
                  </div>
                ))}


              
                            
              {method != "Goal Programming" && <p><strong>Objective Function Value:</strong> Z = {output.z ? Number(output.z).toFixed(5).replace(/\.?0+$/, '') : 'N/A'}</p>}

              <p><strong>Decision Variables:</strong></p>
                {method !== "Goal Programming" && (
                  <ul>
                    {output.outputBasicVariables &&
                    output.outputBasicVariables[output.outputBasicVariables.length - 1] &&
                    output.x ? (
                      output.outputBasicVariables[output.outputBasicVariables.length - 1].map(
                        (varName, idx) => {
                          if (varName !== 'z') {
                            let value = Number(output.x[idx - 1]).toFixed(5).replace(/\.?0+$/, '');
                            if (varName.endsWith("(n)")) {
                              varName = varName.slice(0, -3);
                              value = `-${value}`;
                            }
                            return <li key={idx}>{varName} = {value}</li>;
                          }
                          return null;
                        }
                      )
                    ) : (
                      <li>No decision variables available</li>
                    )}
                  </ul>
                )}

                {method === "Goal Programming" && (
                  <ul>
                    {output.outputBasicVariables &&
                    output.outputBasicVariables[output.outputBasicVariables.length - 1] &&
                    output.x ? (
                      output.outputBasicVariables[output.outputBasicVariables.length - 1].map(
                        (varName, idx) => {
                          let value;
                          if (typeof output.x[idx] === 'string') {
                            value = output.x[idx].replace(
                              /(-?\d*\.?\d+(?:e[+-]?\d+)?)\*(\w+)/,
                              (match, number, variable) => {
                                const roundedNumber = Number(number).toFixed(5).replace(/\.?0+$/, '');
                                return roundedNumber === '0' || roundedNumber === '-0'
                                  ? '0'
                                  : `${roundedNumber}*${variable}`;
                              }
                            );
                          } else {
                            value = output.x[idx] !== undefined
                              ? Number(output.x[idx]).toFixed(5).replace(/\.?0+$/, '')
                              : '0';
                          }

                          if (varName.endsWith('-')) {
                            varName = varName.slice(0, -1);
                            value = `-${value}`;
                          }

                          return <li key={idx}>{varName} = {value}</li>;
                        }
                      )
                    ) : (
                      <li>No decision variables available</li>
                    )}
                  </ul>
                )}

              {method === "Goal Programming" && output.satisfied && (
                <>
                  <h3>Goal Satisfaction</h3>
                  <ul>
                    {Object.entries(output.satisfied).map(([key, value], index) => (
                      <li key={index}>Goal {index + 1}: {value ? "Satisfied" : "Not satisfied"}</li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          )}

          {/* Iteration Tables */}
          <h2>Solution Steps</h2>
          {output.output && output.outputVariables && output.outputBasicVariables ? 
            output.output.map((iterationMatrix, iterationIndex) => (
              <div key={iterationIndex} className="iteration-table">
                <h3>Iteration {iterationIndex + 1}</h3>
                <table border="1">
                  <thead>
                    <tr>
                      <th>Basic Variables</th>
                      {output.outputVariables[iterationIndex] && output.outputVariables[iterationIndex].map((colName, colIndex) => (
                        <th key={colIndex}>{colName}</th>
                      ))}
                      <th>Solution</th>
                    </tr>
                  </thead>
                  <tbody>
                    {iterationMatrix.map((row, rowIndex) => (
                      <tr key={rowIndex}>
                        <td>{output.outputBasicVariables[iterationIndex] && output.outputBasicVariables[iterationIndex][rowIndex]}</td>
                        {row.map((cell, cellIndex) => (
                          <td key={cellIndex}>
                            {typeof cell === 'string' 
                              ? cell.replace(/(-?\d*\.?\d+(?:e[+-]?\d+)?)\*(\w+)/, (match, number, variable) => {
                                  const roundedNumber = Number(number).toFixed(5).replace(/\.?0+$/, '');
                                  return roundedNumber === '0' || roundedNumber === '-0'  ? '0' : `${roundedNumber}*${variable}`;
                                }) 
                              : (cell !== undefined ? Number(cell).toFixed(5).replace(/\.?0+$/, '') : '0')
                            }
                          </td>                
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )) : 
            <p>No iteration data available</p>
                }
        </div>
      )}
    </div>
  )
}

export default App