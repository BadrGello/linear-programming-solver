# Linear programming solver

Type in a linear programming problem and see the answer with every step of the working.

![The solver](images/linear-programming-solver.jpg)

It can solve problems with four methods:

- **Simplex**, for problems where every constraint is ≤
- **Big-M** and **Two-Phase**, which also handle ≥ and =
- **Goal programming**, for several goals in order of priority

## Example

Maximise `3x + 5y`, where `x + y ≤ 6` and `x + 3y ≤ 12`. The answer is 24, at `x = 3` and `y = 3`. The solver also shows the three tables it went through to get there.

## Run it

You need Python and Node.js. Start both parts, each in its own terminal:

```bash
cd backend
pip install -r requirements.txt
python main.py
```

```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:5173.

## Made by

Adham Anas, Badr Elsayed and Nourhan Ahmed Arafa, for an operations research course at Alexandria University.
