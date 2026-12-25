# Business flow discovery
Input: timestamped events, service, operation, trace/span IDs, business ID, outcome. Inventory fields and coverage before analysis.
1. Partition by explicit business ID; otherwise trace ID. Never merge unrelated transactions merely by temporal proximity. Flag conflicting identifiers.
2. Normalize UTC timestamps; retain original values. Use explicit parent links and message IDs for causal ordering; timestamps alone provide temporal order.
3. Identify milestones from explicit domain events; propose labels for technical operations only as hypotheses. Deduplicate using event ID; retain retry attempts and distinguish logical outcomes.
4. Build per-instance paths, then aggregate variants. Distinguish parallel branches, loops, asynchronous waits and incomplete observation windows.
5. Calculate observed completion only for eligible started instances with known terminal outcomes; separately report unknown/censored instances. Report counts and denominators.
6. Render Mermaid graph with observed transitions and inferred links distinguished. Show evidence, latency, error counts and confidence. Never claim business loss without validated volume and value.
Validation: ask domain owner to confirm milestone semantics, expected terminal events and correlation keys.
