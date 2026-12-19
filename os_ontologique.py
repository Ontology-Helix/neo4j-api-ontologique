import os
from datetime import datetime
from typing import ClassVar
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from neontology import BaseNode, BaseRelationship, Neo4jConfig, init_neontology

# 1. Connexion à votre base Neo4j locale
os.environ.setdefault("NEO4J_URI", "neo4j://localhost:7687")
os.environ.setdefault("NEO4J_USERNAME", "neo4j")

init_neontology(Neo4jConfig(
    uri=os.environ["NEO4J_URI"],
    username=os.environ["NEO4J_USERNAME"],
    password=os.environ["NEO4J_PASSWORD"]
))

# 2. Définition de l'Ontologie en Python Typé (Neontology / Pydantic)
class ClientNode(BaseNode):
    __primarylabel__: ClassVar[str] = "Client"
    __primaryproperty__: ClassVar[str] = "email"

    email: str
    nom: str
    segment: str = "Standard"

class ActionAuditNode(BaseNode):
    __primarylabel__: ClassVar[str] = "ActionCinetique"
    __primaryproperty__: ClassVar[str] = "action_id"

    action_id: str
    type_action: str
    montant_eur: float
    motif: str
    execute_par: str
    horodatage: str

class ARecuActionRel(BaseRelationship):
    __relationshiptype__: ClassVar[str] = "A_RECU_ACTION"

    source: ClientNode
    target: ActionAuditNode

# 3. Couche Cinétique : Exposition via API FastAPI
app = FastAPI(
    title="OS Ontologique E-Commerce",
    description="Couche sémantique et cinétique pilotée par ontologie",
    version="1.0.0"
)

class DemandeGesteCommercial(BaseModel):
    email_client: str
    montant_bon_achat: float
    motif: str
    agent_ou_operateur: str = "Agent_IA_Retention"

@app.post("/actions/geste-commercial")
def executer_geste_commercial(demande: DemandeGesteCommercial):
    if demande.montant_bon_achat > 50.0:
        raise HTTPException(
            status_code=403,
            detail="Règle Ontologique violée : Un agent IA ne peut pas émettre un bon > 50€ sans validation humaine."
        )

    client = ClientNode(email=demande.email_client, nom="Marie Dupont", segment="VIP")
    client.merge()

    action_id = f"ACT-{int(datetime.now().timestamp())}"
    action = ActionAuditNode(
        action_id=action_id,
        type_action="Emission_Bon_Achat",
        montant_eur=demande.montant_bon_achat,
        motif=demande.motif,
        execute_par=demande.agent_ou_operateur,
        horodatage=datetime.now().isoformat()
    )
    action.merge()

    rel = ARecuActionRel(source=client, target=action)
    rel.merge()

    return {
        "statut": "Action exécutée et auditée",
        "action_id": action_id,
        "client": demande.email_client,
        "montant": demande.montant_bon_achat
    }
