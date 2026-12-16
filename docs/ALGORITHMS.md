# Search and ordering

## Dijkstra

Suppose S → T costs 8, S → A costs 2 and A → T costs 3. Pop S at zero. Queue A at 2 and T at 8. Pop A and improve T to 5. Pop T and follow parents back through A to S. Stop before the stale 8 entry. Each settled node counts once.
