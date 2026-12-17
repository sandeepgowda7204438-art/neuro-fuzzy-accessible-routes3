# Neuro-Fuzzy Accessible Campus Route Recommender

**Course topic:** Real-time wheelchair-accessible campus routing with a neural risk predictor, fuzzy accessibility scoring, and a genetic route optimizer.

This standalone project demonstrates how soft-computing methods can help a wheelchair user choose a safer route as crowding and temporary obstructions change. It runs against a clearly labeled synthetic sensor stream, so it works without campus hardware or a downloaded dataset. The project is designed as a course prototype; its scores are not safety certifications.

## What it does

- A small feed-forward neural network learns from generated examples and predicts the chance that an edge will become difficult to pass in the next five minutes.
- A Mamdani-style fuzzy inference system combines slope, crowding, current obstruction, and predicted risk into an interpretable edge risk score.
- A genetic algorithm searches valid campus paths and ranks them using distance, cumulative fuzzy risk, and predicted blockage.
- A live simulator updates edge conditions. Use the terminal stream or a browser dashboard backed by a JSON API.

The sample campus map and sensor values are synthetic. Replace `accessroute/network.py` and the sensor source in `accessroute/simulator.py` with real campus data before any field deployment.

## Start in two minutes

Python 3.10 or newer is required. The routing and simulation core uses only the Python standard library.

```powershell
cd soft_computing_accessible_routes
python -m pip install -e .
python -m accessroute --once
python -m accessroute
```

The install command makes the package available. The next command prints one recommendation. The last command streams new recommendations every three seconds; press `Ctrl+C` to stop.

For the browser dashboard and REST API:

```powershell
python -m pip install -r requirements.txt
uvicorn accessroute.api:app --app-dir src --reload
```

Open <http://127.0.0.1:8000>. The dashboard refreshes every three seconds. API endpoints are `/api/v1/state`, `/api/v1/step`, and `/api/v1/health`.

## Example terminal output

```text
Tick 01 | Main Gate -> Administration
Recommended: Main Gate -> North Ramp -> Library Walk -> Administration (163 m, risk 0.22)
Alternatives: Main Gate -> Central Quad -> Library Walk -> Administration (172 m, risk 0.31)
```

Exact route and scores vary with the synthetic sensor seed.

## Soft-computing methods

| Method | Role in the project | Output |
| --- | --- | --- |
| Neural network | Learns a nonlinear mapping from current crowding, obstruction, slope, and surface roughness to a short-term blockage probability | `forecast_blockage` between 0 and 1 |
| Fuzzy logic | Applies overlapping low/medium/high memberships and interpretable rules to combine physical and live conditions | `edge_risk` between 0 and 1 |
| Genetic algorithm | Evolves route chromosomes with tournament selection, crossover at shared waypoints, mutation, and elitism | Ranked feasible paths |

### Decision flow

```text
Live edge readings -> neural five-minute risk forecast -> fuzzy edge risk
        -> genetic route search -> recommended accessible path + alternatives
```

## Project structure

```text
src/accessroute/
  api.py          FastAPI endpoints and dashboard page
  cli.py          Terminal live stream
  fuzzy.py        Membership functions and fuzzy rules
  network.py      Example campus graph and accessible path enumeration
  neural.py       Tiny neural network and synthetic training generator
  optimizer.py    Genetic path optimizer
  simulator.py    Reproducible changing sensor stream and decision engine
  templates/      Browser dashboard
docs/PROJECT_REPORT.md
```

## Publish this repository to GitHub

The project folder is already initialized as a Git repository on branch `main`. After creating an empty GitHub repository named `neuro-fuzzy-accessible-routes`, run these commands from this folder, replacing the two identity values and username:

```powershell
git config user.name "Your Name"
git config user.email "you@example.com"
git add .
git commit -m "Add neuro-fuzzy accessible route recommender"
git remote add origin https://github.com/<your-username>/neuro-fuzzy-accessible-routes.git
git push -u origin main
```

## Experiment and presentation ideas

1. Run the simulator with several seeds and record route distance, fuzzy risk, and number of edges with high predicted blockage.
2. Compare the genetic optimizer to a shortest-distance baseline on the same stream.
3. Vary the genetic population size, mutation rate, and generations; discuss recommendation stability and computation time.
4. Remove one input at a time (for example, forecast risk) to show how the route changes.
5. Replace generated training examples with labeled campus observations and evaluate precision, recall, and calibration using a held-out set.

The repository does not claim measured accuracy: all current training labels and live sensor conditions are generated for demonstration.

## Topic registration

**Topic to register:** *Real-Time Wheelchair-Accessible Campus Route Recommendation Using Neuro-Fuzzy Risk Prediction and Genetic Algorithms.*

**Teammates:** Add registered teammate names to the class Excel sheet when it is shared. No teammate names are assumed in this project.

## Limitations and responsible use

- Synthetic data demonstrates the pipeline, not real-world performance.
- The map has illustrative slopes and surfaces; routes must be surveyed and validated by campus accessibility experts.
- A low model score cannot guarantee a clear path. Keep a user override and provide current sensor timestamps in a production system.
- This prototype is decision support only and must not replace accessibility audits, emergency planning, or user judgment.

See [the course project report](docs/PROJECT_REPORT.md) for the problem statement, methodology, algorithms, evaluation plan, and conclusion.


## Output screenshots

- [Dashboard synthetic preview](docs/screenshots/dashboard-preview.svg)
- [Verified one-shot CLI output](docs/screenshots/cli-output.svg)

The dashboard image shows a static synthetic state. Live refresh requires the optional FastAPI dependencies and a running Uvicorn service. The CLI output was recorded from a one-shot run using the default seed.
