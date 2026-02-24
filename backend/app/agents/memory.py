from langgraph.checkpoint.memory import MemorySaver

# For production, we would use a Postgres-backed checkpointer
# For now, we use MemorySaver for state persistence within a session
memory = MemorySaver()
