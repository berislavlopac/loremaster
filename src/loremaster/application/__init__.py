"""Use cases, and the ports they need from the outside world.

The play loop is a LangGraph graph and lives here: it is the orchestration of a
turn, not an implementation detail behind a port. Depends on the domain and on
the orchestration framework; never on infrastructure.
"""
