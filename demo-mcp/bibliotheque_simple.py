
"""
Serveur MCP minimal : une petite bibliothèque.

Lancer :
    uv run python bibliotheque_simple.py          (stdio)
    uv run python bibliotheque_simple.py --http   (http://127.0.0.1:8001/mcp)
"""

import sys

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

mcp = MCPServer("bibliotheque")


# --- Modèle de données ---
class Livre(BaseModel):
    code: str
    titre: str
    auteur: str
    disponible: bool


# --- Catalogue ---
CATALOGUE = {
    "LIV-001": Livre(
        code="LIV-001",
        titre="Le Petit Prince",
        auteur="Saint-Exupéry",
        disponible=True
    ),
    "LIV-002": Livre(
        code="LIV-002",
        titre="L'Étranger",
        auteur="Albert Camus",
        disponible=False
    ),
    "LIV-003": Livre(
        code="LIV-003",
        titre="Le Prophète",
        auteur="Khalil Gibran",
        disponible=True
    ),
}


# --- Outil 1 : Lister les livres ---
@mcp.tool()
def lister_livres() -> list[Livre]:
    """Renvoie tous les livres du catalogue."""
    return list(CATALOGUE.values())


# --- Outil 2 : Rechercher des livres ---
@mcp.tool()
def rechercher_livres(texte: str) -> list[Livre]:
    """Recherche des livres par code, titre ou auteur."""
    texte = texte.lower()

    return [
        livre
        for livre in CATALOGUE.values()
        if texte in livre.code.lower()
        or texte in livre.titre.lower()
        or texte in livre.auteur.lower()
    ]


# --- Outil 3 : Emprunter un livre ---
@mcp.tool()
def emprunter_livre(code: str) -> Livre:
    """Emprunte un livre disponible à partir de son code."""

    livre = CATALOGUE.get(code)

    if livre is None:
        raise ToolError(f"Aucun livre avec le code {code}.")

    if not livre.disponible:
        raise ToolError(f"Le livre {code} n'est pas disponible.")

    livre.disponible = False

    return livre


# --- Démarrage du serveur ---
if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")

# --- Outil 3 : Emprunter un livre ---
@mcp.tool()
def emprunter_livre(code: str) -> Livre:  # noqa: F811
    """Emprunte un livre disponible à partir de son code."""

    livre = CATALOGUE.get(code)

    if livre is None:
        raise ToolError(f"Aucun livre avec le code {code}.")

    if not livre.disponible:
        raise ToolError(f"« {livre.titre} » est déjà emprunté.")

    livre.disponible = False
    return livre


# --- Ressource : un document que l'application peut lire ---
@mcp.resource("bibliotheque://reglement")
def reglement() -> str:
    """Règlement de prêt de la bibliothèque."""
    return "Durée de prêt : 14 jours. Trois livres au plus par lecteur."


# --- Prompt : un modèle de demande choisi par l'utilisateur ---
@mcp.prompt()
def conseil_lecture(theme: str) -> str:
    """Demande un conseil de lecture sur un thème."""
    return (
        f"Conseille-moi un livre disponible sur le thème « {theme} », "
        "en une phrase."
    )


# --- Démarrage du serveur ---
if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run("streamable-http", port=8001)
    else:
        mcp.run()

