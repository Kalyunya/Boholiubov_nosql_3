// Запит 1. Thriller movies with average rating > 4.0

MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre {name: 'Thriller'})
MATCH (u:User)-[r:RATED]->(m)
WITH m, avg(r.rating) AS averageRating, count(r) AS ratingsCount
WHERE averageRating > 4.0
RETURN
    m.movieId AS movieId,
    m.title AS title,
    round(averageRating, 2) AS averageRating,
    ratingsCount
ORDER BY averageRating DESC, ratingsCount DESC;

// Запит 2. Users who rated more than 50 movies with rating 5

MATCH (u:User)-[r:RATED]->(:Movie)
WHERE r.rating = 5
WITH u, count(r) AS fiveStarRatings
WHERE fiveStarRatings > 50
RETURN
    u.userId AS userId,
    u.gender AS gender,
    u.age AS age,
    fiveStarRatings
ORDER BY fiveStarRatings DESC;

// Запит 3. Movies highly rated by both users (userId 1 and 2)

MATCH (u1:User {userId: 1})-[r1:RATED]->(m:Movie)
MATCH (u2:User {userId: 2})-[r2:RATED]->(m)
WHERE r1.rating >= 4 AND r2.rating >= 4
RETURN
    m.movieId AS movieId,
    m.title AS title,
    r1.rating AS user1Rating,
    r2.rating AS user2Rating
ORDER BY m.title;

// Запит 4. Average rating and number of ratings by genre
MATCH (g:Genre)<-[:HAS_GENRE]-(m:Movie)<-[r:RATED]-(:User)
WITH g, avg(r.rating) AS averageRating, count(r) AS ratingsCount
RETURN
    g.name AS genre,
    round(averageRating, 2) AS averageRating,
    ratingsCount
ORDER BY averageRating DESC, ratingsCount DESC;

// Запит 5. Recommendations: users with similar tastes also watched
MATCH (target:User {userId: 1})-[targetRating:RATED]->(watched:Movie)
WHERE targetRating.rating >= 4

MATCH (similar:User)-[similarRating:RATED]->(watched)
WHERE similar.userId <> target.userId
  AND similarRating.rating >= 4

MATCH (similar)-[recommendation:RATED]->(recommended:Movie)
WHERE recommendation.rating >= 4
  AND NOT EXISTS {
      MATCH (target)-[:RATED]->(recommended)
  }

WITH recommended,
     count(DISTINCT similar) AS similarUsers,
     avg(recommendation.rating) AS averageRating

RETURN
    recommended.movieId AS movieId,
    recommended.title AS title,
    similarUsers,
    round(averageRating, 2) AS averageRating
ORDER BY similarUsers DESC, averageRating DESC
LIMIT 20;

// Запит 6. Shortest path between two users through rated movies
MATCH (u1:User {userId: 1}),
      (u2:User {userId: 2})

MATCH path = shortestPath((u1)-[:RATED*..6]-(u2))

RETURN
    [node IN nodes(path) |
        CASE
            WHEN node:User THEN 'User ' + toString(node.userId)
            WHEN node:Movie THEN node.title
        END
    ] AS path,
    length(path) AS pathLength;