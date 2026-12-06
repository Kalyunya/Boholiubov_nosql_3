// Part 5.1 — Step 1: Create movie-to-movie relationships

MATCH (m1:Movie)<-[r1:RATED]-(u:User)-[r2:RATED]->(m2:Movie)
WHERE r1.rating >= 4
  AND r2.rating >= 4
  AND m1.movieId < m2.movieId

WITH m1, m2, count(u) AS weight

WHERE size([(m1)<-[:RATED]-() | 1]) > 20
  AND size([(m2)<-[:RATED]-() | 1]) > 20

WITH m1, m2, weight
ORDER BY weight DESC
LIMIT 50000

MERGE (m1)-[co:CO_RATED]-(m2)
SET co.weight = weight;

// Step 2: Create an in-memory graph projection

CALL gds.graph.project(
    'movieGraph',
    'Movie',
    {
        CO_RATED: {
            orientation: 'UNDIRECTED',
            properties: 'weight'
        }
    }
)
YIELD graphName, nodeCount, relationshipCount
RETURN graphName, nodeCount, relationshipCount;

// 5.1 - 
CALL gds.pageRank.stream('movieGraph', {
    maxIterations: 20,
    dampingFactor: 0.85,
    relationshipWeightProperty: 'weight'
})
YIELD nodeId, score
RETURN
    gds.util.asNode(nodeId).movieId AS movieId,
    gds.util.asNode(nodeId).title AS title,
    round(score, 5) AS pageRank
ORDER BY pageRank DESC
LIMIT 10;