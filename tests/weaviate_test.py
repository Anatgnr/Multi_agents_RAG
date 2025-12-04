import json
import pytest
import weaviate
from weaviate.classes.config import Configure, Property, DataType

@pytest.fixture(scope="module")
def client():
    """Fixture pour créer une connexion à Weaviate."""
    with weaviate.connect_to_local() as client:
        yield client

def test_weaviate_connection(client):
    """Teste la connexion à Weaviate."""
    is_ready = client.is_ready()
    assert is_ready, "❌ Le serveur Weaviate n'est pas prêt"
    print("✔️ Connexion OK")

def test_create_schema(client):
    """Teste la création du schéma dans Weaviate."""
    print("\n📐 Création du schéma…")
    # Supprimer la classe si elle existe déjà
    try:
        client.collections.delete("DocumentChunk")
    except:
        pass

    # Créer la classe
    collection = client.collections.create(
        name="DocumentChunk",
        properties=[
            Property(name="text", data_type=DataType.TEXT),
            Property(name="source", data_type=DataType.TEXT),
            Property(name="page", data_type=DataType.INT),
        ],
        vector_config=weaviate.classes.config.Configure.Vectors.self_provided(),
    )
    print("✔️ Schéma créé")

    # Vérifier que la classe existe
    assert client.collections.exists("DocumentChunk"), "❌ La classe DocumentChunk n'existe pas"

def test_insert_vector(client):
    """Teste l'insertion d'un vecteur dans Weaviate."""
    print("\n🧱 Insertion d'un chunk vectorisé…")
    collection = client.collections.get("DocumentChunk")
    example_text = "La génération augmentée par récupération (RAG) combine LLM et recherche vectorielle."
    dummy_vector = [0.1] * 384  # vecteur bidon

    collection.data.insert(
        properties={
            "text": example_text,
            "source": "test.pdf",
            "page": 1,
        },
        vector=dummy_vector,
    )
    print("✔️ Chunk inséré avec succès")

def test_vector_search(client):
    """Teste la recherche vectorielle dans Weaviate."""
    print("\n🔎 Recherche vectorielle…")
    collection = client.collections.get("DocumentChunk")
    dummy_query_vector = [0.1] * 384
    result = collection.query.near_vector(
        near_vector=dummy_query_vector,
        limit=1,
        return_properties=["text", "source", "page"],
    )
    print("Résultat brut :")
    print(json.dumps([obj.properties for obj in result.objects], indent=2, ensure_ascii=False))
    assert len(result.objects) > 0, "❌ Aucun document trouvé"
    print("✔️ Recherche vectorielle OK")
    print("📄 Document retourné :", result.objects[0].properties["text"])

def test_cleanup(client):
    """Teste le nettoyage des données de test dans Weaviate."""
    print("\n🧹 Nettoyage des données de test…")
    try:
        client.collections.delete("DocumentChunk")
        print("✔️ Classe DocumentChunk supprimée")
    except Exception as e:
        raise RuntimeError(f"❌ Erreur lors de la suppression de la classe : {e}")
