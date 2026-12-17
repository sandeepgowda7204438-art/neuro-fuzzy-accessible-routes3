# Course Project Report

## Title

**Real-Time Wheelchair-Accessible Campus Route Recommendation Using Neuro-Fuzzy Risk Prediction and Genetic Algorithms**

## Abstract

Campus paths can become difficult to use when crowds build up or temporary obstructions appear. This project presents a real-time route recommendation prototype for wheelchair users. A feed-forward neural network estimates short-term blockage probability from four edge features: crowd density, current obstruction level, slope, and surface roughness. A fuzzy inference system combines those estimates with the current readings to produce an interpretable accessibility risk score. A genetic algorithm searches feasible step-free paths and ranks them by distance and accumulated predicted risk. A deterministic sensor simulator and optional web dashboard make the full pipeline demonstrable without special hardware. All data and campus measurements in this deliverable are synthetic; real-world accuracy has not been measured.

## Problem statement

Static shortest-path routing does not account for changing crowd levels and temporary access issues. A wheelchair user may benefit from a route that is slightly longer when it has a much lower chance of obstruction. The objective is to demonstrate an adaptive routing pipeline that combines live-style observations with soft-computing methods while keeping the selected path step-free.

## Objectives

1. Represent an example campus as a graph with distance and accessibility-related edge attributes.
2. Train a small neural network to estimate a five-minute blockage probability.
3. Use fuzzy sets and rules to combine uncertain and overlapping edge conditions into one risk score.
4. Use genetic search to produce a ranked list of valid accessible routes.
5. Expose changing conditions through a command-line simulator and browser dashboard.

## System design

The campus is an undirected graph. Nodes represent landmarks; edges represent paths. Each edge has a distance, slope, roughness, crowd reading, and obstruction reading. The simulator updates readings and occasionally introduces a temporary obstruction or crowd spike.

```text
Graph + live readings
        |
        +--> Neural network --> 5-minute blockage probability
                                    |
                                    v
                          Fuzzy risk inference
                                    |
                                    v
                         Genetic route optimizer
                                    |
                         Recommendation + options
```

## Methodology

### Neural network

The model is a 4–6–1 multilayer perceptron with sigmoid activation. Features are normalized to `[0, 1]`. Training examples are generated reproducibly from a nonlinear synthetic event model that assigns higher blockage likelihood to combinations of crowding and obstruction, with slope and roughness also contributing. Binary cross-entropy is optimized with stochastic gradient descent. Because both labels and readings are simulated, this measures software behavior rather than predictive accuracy on a real campus.

### Fuzzy inference

Each normalized input has overlapping low, medium, and high membership functions. The four inputs are slope, crowd level, current obstruction, and neural forecast. The rule base combines antecedents with minimum firing strength. Rule severity increases with slope, crowd, obstruction, and forecast; high-obstruction rules receive extra weight. A weighted centroid returns a continuous risk value from 0 (lower risk) to 1 (higher risk). This makes uncertain boundaries gradual rather than forcing a reading into exactly one category.

### Genetic algorithm

Each chromosome is a simple step-free path through the campus graph. A population is initialized from valid paths. Tournament selection chooses parents; crossover joins path segments at a shared waypoint when the result remains valid; mutation replaces a chromosome with another feasible path; elitism preserves the best candidates. The objective is:

```text
route_cost = total_distance_m
           + 115 * sum(edge_fuzzy_risk)
           + 75 * sum(edge_forecast_blockage)
```

This is an illustrative preference function. Its coefficients should be calibrated with wheelchair users and accessibility specialists before field use. The system returns the best route and runner-up alternatives.

## Implementation

The core is written in Python 3.10+ using only the standard library. The optional FastAPI layer serves the dashboard and JSON API. The project includes a command-line live stream and selectable start/destination nodes. The seed parameter makes simulation runs reproducible.

## Evaluation plan

For a proper empirical evaluation, collect consented, timestamped campus readings and verified accessibility labels. Separate training, validation, and test periods chronologically. Report blockage prediction precision, recall, F1, Brier score, and calibration. Compare the proposed route with a shortest-distance baseline using total route distance, observed obstruction exposure, slope exposure, and user-rated usefulness. Repeat across random seeds and disclose failures and inaccessible edges.

No empirical accuracy, safety improvement, or user-study result is claimed in this prototype.

## Expected demonstration

During a demonstration, launch the dashboard and observe the route and edge risk values update. At selected ticks the simulator reports an obstruction or a crowd spike. The genetic search may then recommend another step-free path. Students can change the seed, route endpoints, and genetic parameters to discuss the effect of each soft-computing component.

## Limitations and future work

- Replace synthetic topology and readings with an audited campus graph and actual sensor or user reports.
- Validate the neural model on representative, consented data and measure calibration under distribution shift.
- Add freshness handling, outlier filtering, and explainable reasons for each recommendation.
- Calibrate route preferences with wheelchair users; support individual needs and user override.
- Add a shortest-path baseline and systematic logged experiments before making performance claims.
- Verify all paths and provide a safe fallback when sensor data are missing.

## Conclusion

This project gives a complete, runnable demonstration of three soft-computing methods in a changing accessibility problem. The neural network forecasts blockage, fuzzy logic represents uncertain edge risk, and a genetic algorithm searches for a low-cost accessible route. Its contribution is an educational end-to-end prototype and evaluation plan; real deployment requires real data, field validation, and accessibility review.

## Registration details

- **Topic:** Real-Time Wheelchair-Accessible Campus Route Recommendation Using Neuro-Fuzzy Risk Prediction and Genetic Algorithms.
- **Registered teammates:** To be filled in the course Excel sheet when it is shared.
- **Project repository:** To be added after publication.
