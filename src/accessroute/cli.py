"""Terminal live route recommender."""

from __future__ import annotations

import argparse
import time

from .network import NODES
from .simulator import CampusEngine


def main() -> None:
    parser = argparse.ArgumentParser(description="Neuro-fuzzy accessible campus route recommender")
    parser.add_argument("--once", action="store_true", help="print one live route recommendation and exit")
    parser.add_argument("--interval", type=float, default=3.0, help="seconds between simulated readings")
    parser.add_argument("--from", dest="start", default="gate", choices=tuple(NODES), help="source node id")
    parser.add_argument("--to", dest="destination", default="admin", choices=tuple(NODES), help="destination node id")
    parser.add_argument("--seed", type=int, default=17, help="sensor and model random seed")
    args = parser.parse_args()
    engine = CampusEngine(seed=args.seed)
    try:
        while True:
            state = engine.step(args.start, args.destination)
            route = state["recommended"]
            print(f"Tick {state['tick']:02d} | {state['source_name']} -> {state['destination_name']}")
            print(f"Recommended: {route['name']} ({route['distance_m']:.0f} m, fuzzy risk {route['risk']:.2f})")
            if state["alternatives"]:
                alternate = state["alternatives"][0]
                print(f"Alternative:  {alternate['name']} ({alternate['distance_m']:.0f} m, fuzzy risk {alternate['risk']:.2f})")
            if state["event"]:
                print(f"Live update:   {state['event']}")
            if args.once:
                break
            print("Synthetic sensor stream; press Ctrl+C to stop.\n")
            time.sleep(max(0.2, args.interval))
    except KeyboardInterrupt:
        print("\nLive routing stopped.")


if __name__ == "__main__":
    main()
