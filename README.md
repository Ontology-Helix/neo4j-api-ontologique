# neo4j-api-ontologique

Démonstrateur de formation : une API au-dessus d'un graphe Neo4j, modèle typé avec neontology et pydantic, servie par FastAPI.

## Démarrer

```
cp .env.example .env    # renseigner NEO4J_PASSWORD
pip install fastapi uvicorn neontology pydantic
uvicorn os_ontologique:app --reload
```

Données entièrement inventées pour l'exercice : aucune donnée réelle. Le fichier `.env` n'est jamais versionné.
