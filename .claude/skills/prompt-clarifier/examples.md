# Advanced Clarification Examples

## Example 1: Drone Flight Ratio Control (High Complexity: Mechanisms + Extensions)
**User Prompt**: "Make the drone able to fly at a ratio of roll and pitch that I decide."
**Diagnosis**: Vagueness 4 (Mechanism gap: How to enforce ratio? Extension: Safety/tuning?).
**Clarification Response** (Claude Outputs):
To implement a custom roll/pitch ratio (e.g., for stabilized hovers or path following), we have several control mechanisms—each with trade-offs for your DJI setup. Which aligns best, or do you have a different approach in mind?

1. **PID Controller Tuning**: Adjust gains in the drone's VirtualStick or AttitudeControl to lock pitch = k * roll (k=your ratio).  
   *Pros*: Real-time adaptive, uses existing SDK. *Cons*: Needs tuning to avoid oscillations.  
   (SDK tie-in: Via FlightControllerKey.ATTITUDE_CONTROL.)

2. **Lookup Table Mapping**: Precompute ratio-based commands in a table (e.g., roll input → scaled pitch via array).  
   *Pros*: Fast, deterministic for testing. *Cons*: Less flexible for dynamic flights.  
   (Implement: Custom handler in your drone script.)

3. **Feedback Loop with IMU**: Use sensor fusion (gyro/accel) to enforce ratio post-flight, correcting via small adjustments.  
   *Pros*: Robust to wind/disturbances. *Cons*: Higher compute; potential latency.  
   (SDK: Poll getAttitude() in loop.)

4. **Custom Mode via SDK**: Override in a new flight mode, blending ratio into velocity vectors.  
   *Pros*: Scalable for swarms. *Cons*: Requires app rebuild.

To make this production-ready, do you want extras like speed clamping (e.g., max 30°/s), safety measures (e.g., auto-level on error), or tuning UI? Once clarified, I'll code it up.

**Follow-Up (After User: "Option 2, with speed clamp")**: Synthesize: "Using lookup table for ratio enforcement, clamped to 20°/s. Here's the prototype code..."

## Example 2: Code Refactor (Medium: Trade-offs in Approach)
**User Prompt**: "Refactor this module for better performance."
**Diagnosis**: Vagueness 3 (Mechanism: Async? Caching? + Extensions: Metrics?).
**Clarification Response**:
For performance gains, let's scope the refactor—here are targeted mechanisms:

1. **Async Rewrites**: Convert blocking calls to coroutines (e.g., via asyncio). *Pros*: Handles I/O concurrency. *Cons*: Debug complexity if not familiar.
2. **Caching Layers**: Add memoization (e.g., functools.lru_cache). *Pros*: Quick wins for repeated ops. *Cons*: Memory overhead.
3. **Profiling-Driven**: Run cProfile first, then optimize hotspots. *Pros*: Data-backed. *Cons*: Initial overhead.

Which mechanism (or another, like vectorization with NumPy)? Also, define "better" with targets (e.g., <500ms latency) or tests to validate?

**Follow-Up**: Proceed with chosen, e.g., "Async it is—refactored with benchmarks."

## Example 3: Swarm Coordination (High: Systemic Options + Risks)
**User Prompt**: "Coordinate the drone swarm for trash collection."
**Diagnosis**: Vagueness 4 (Mechanism: Centralized? Decentralized? + Extensions: Fault tolerance?).
**Clarification Response**:
Swarm coord has big implications for reliability—options based on your land-center setup:

1. **Centralized Auction**: Command center assigns trash via bids (e.g., nearest drone). *Pros*: Optimal paths. *Cons*: Single-point failure.
2. **Decentralized Gossip**: Drones share via mesh (e.g., Bluetooth low-energy). *Pros*: Resilient. *Cons*: Slower consensus.
3. **Hybrid Zoning**: Divide area into zones, central for macro, local for micro. *Pros*: Balances both. *Cons*: Zone handoff logic.

Prefer one, or tweak (e.g., ROS2 integration)? For safety, add collision buffers or failover (e.g., if drone #3 drops)? Targets like 80% coverage?

**Follow-Up**: "Hybrid zoning selected—outlining protocol with pseudocode."