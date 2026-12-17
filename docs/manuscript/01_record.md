# Record states and storage

An experiment node is provisional, frozen, or answered. Frozen nodes
represent preregistrations. The tree rejects an attempt to answer a frozen node
directly and rejects conflicting declarations of its run command. Answered
nodes carry a terminal outcome, including dead ends, and are preserved as
part of the research record.

The store persists a schema-checked JSON representation. Local scripts
orchestrate the engine for deliberate initialization, recording, reports, and
manuscript-variable generation. Initialization refuses to overwrite an existing store unless explicitly
forced. Use a retained store to inspect the example.
