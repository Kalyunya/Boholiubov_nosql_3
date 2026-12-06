// Крок 1. Пошук вузлів із найбільшою кількістю зв'язків

MATCH (n)
OPTIONAL MATCH (n)-[r]-()

WITH n, labels(n) AS nodeLabels, count(r) AS degree

RETURN
    nodeLabels AS labels,
    CASE
        WHEN n:User THEN 'User ' + toString(n.userId)
        WHEN n:Movie THEN n.title
        WHEN n:Genre THEN n.name
        ELSE elementId(n)
    END AS node,
    degree AS relationshipsCount

ORDER BY relationshipsCount DESC
LIMIT 30;

// Крок 2. Кількість зв'язків для кожного жанру

MATCH (g:Genre)
OPTIONAL MATCH (g)-[r]-()

RETURN
    g.name AS genre,
    count(r) AS relationshipsCount

ORDER BY relationshipsCount DESC;

// Крок 3. Користувачі з найбільшою кількістю оцінок

MATCH (u:User)
OPTIONAL MATCH (u)-[r:RATED]->()

RETURN
    u.userId AS userId,
    count(r) AS ratingsCount

ORDER BY ratingsCount DESC
LIMIT 10;

// Крок 4. Порівняння ступенів вузлів за типами

MATCH (n)
OPTIONAL MATCH (n)-[r]-()

WITH n, labels(n) AS nodeLabels, count(r) AS degree
UNWIND nodeLabels AS nodeLabel

RETURN
    nodeLabel AS nodeType,
    count(*) AS nodesCount,
    round(avg(degree), 2) AS averageDegree,
    percentileCont(degree, 0.95) AS percentile95,
    max(degree) AS maxDegree

ORDER BY maxDegree DESC;