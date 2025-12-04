import weaviate
from weaviate.classes.config import Configure, Property, DataType
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class WeaviateClient:
    """
    Client Weaviate pour gestion vectorielle RAG.
    Supporte Weaviate 1.34.2+ avec API v4.
    """

    def __init__(self, url: str = "http://localhost:8080", class_name: str = "DocumentChunk"):
        """
        Initialise le client Weaviate.
        
        Args:
            url: URL du serveur Weaviate
            class_name: Nom de la collection/classe
        """
        try:
            self.client = weaviate.connect_to_local(host="localhost", port=8080)
            self.class_name = class_name
            logger.info(f"✅ Connecté à Weaviate sur {url}")
            self._ensure_schema()
        except Exception as e:
            logger.error(f"❌ Erreur connexion Weaviate: {e}")
            raise

    def _ensure_schema(self):
        """Crée le schéma DocumentChunk s'il n'existe pas."""
        try:
            if not self.client.collections.exists(self.class_name):
                self.client.collections.create(
                    name=self.class_name,
                    description="Chunk de document pour RAG",
                    properties=[
                        Property(name="text", data_type=DataType.TEXT),
                        Property(name="source", data_type=DataType.TEXT),
                        Property(name="page", data_type=DataType.INT),
                        Property(name="chunk_id", data_type=DataType.TEXT),
                        Property(name="chunk_index", data_type=DataType.INT),
                        Property(name="start_token", data_type=DataType.INT),
                        Property(name="end_token", data_type=DataType.INT),
                    ],
                    vector_config=Configure.Vectors.self_provided(),
                )
                logger.info(f"📐 Schéma '{self.class_name}' créé")
            else:
                logger.info(f"📐 Schéma '{self.class_name}' existe déjà")
        except Exception as e:
            logger.error(f"❌ Erreur création schéma: {e}")
            raise

    def add_chunk(
        self,
        text: str,
        vector: List[float],
        source: str,
        page: Optional[int] = None,
        chunk_id: Optional[str] = None,
        chunk_index: Optional[int] = None,
        start_token: Optional[int] = None,
        end_token: Optional[int] = None,
    ) -> str:
        """
        Ajoute un chunk vectorisé à Weaviate.
        
        Args:
            text: Contenu du chunk
            vector: Embedding vectoriel
            source: Chemin du fichier source
            page: Numéro de page (optionnel)
            chunk_id: UUID unique du chunk
            chunk_index: Index du chunk
            start_token: Position token de début
            end_token: Position token de fin
            
        Returns:
            ID du document créé
        """
        try:
            collection = self.client.collections.get(self.class_name)
            uuid = collection.data.insert(
                properties={
                    "text": text,
                    "source": source,
                    "page": page,
                    "chunk_id": chunk_id,
                    "chunk_index": chunk_index,
                    "start_token": start_token,
                    "end_token": end_token,
                },
                vector=vector,
            )
            logger.debug(f"✅ Chunk inséré: {chunk_id} (source: {source})")
            return uuid
        except Exception as e:
            logger.error(f"❌ Erreur insertion chunk: {e}")
            raise

    def add_chunks(
        self,
        chunks: List[Dict],
        embeddings: List[List[float]],
    ) -> int:
        """
        Ajoute plusieurs chunks vectorisés (batch).
        
        Args:
            chunks: Liste de chunks du Chunker (avec source, page, chunk_id, etc.)
            embeddings: Embedding correspondants du Embedding Agent
            
        Returns:
            Nombre de chunks insérés
        """
        if len(chunks) != len(embeddings):
            raise ValueError(
                f"Mismatch: {len(chunks)} chunks vs {len(embeddings)} embeddings"
            )

        count = 0
        try:
            for chunk, embedding in zip(chunks, embeddings):
                self.add_chunk(
                    text=chunk["text"],
                    vector=embedding,
                    source=chunk.get("source", "unknown"),
                    page=chunk.get("page"),
                    chunk_id=chunk.get("chunk_id"),
                    chunk_index=chunk.get("chunk_index"),
                    start_token=chunk.get("start_token"),
                    end_token=chunk.get("end_token"),
                )
                count += 1
            logger.info(f"✅ {count}/{len(chunks)} chunks insérés avec succès")
            return count
        except Exception as e:
            logger.error(f"❌ Erreur insertion batch: {e}")
            raise

    def query_similar(
        self,
        query_vector: List[float],
        limit: int = 5,
    ) -> List[Dict]:
        """
        Recherche vectorielle des chunks similaires.
        
        Args:
            query_vector: Vecteur requête
            limit: Nombre de résultats max
            
        Returns:
            Liste des chunks avec distances
        """
        try:
            collection = self.client.collections.get(self.class_name)
            results = collection.query.near_vector(
                near_vector=query_vector,
                limit=limit,
                return_properties=[
                    "text",
                    "source",
                    "page",
                    "chunk_id",
                    "chunk_index",
                ],
            )
            
            formatted_results = [
                {
                    "text": obj.properties.get("text"),
                    "source": obj.properties.get("source"),
                    "page": obj.properties.get("page"),
                    "chunk_id": obj.properties.get("chunk_id"),
                    "distance": obj.metadata.distance if obj.metadata else None,
                }
                for obj in results.objects
            ]
            logger.info(f"🔍 Recherche: {len(formatted_results)} résultats")
            return formatted_results
        except Exception as e:
            logger.error(f"❌ Erreur recherche: {e}")
            raise

    def count_chunks(self) -> int:
        """Compte le nombre total de chunks stockés."""
        try:
            collection = self.client.collections.get(self.class_name)
            count = collection.aggregate.over_all().total_count
            logger.info(f"📊 Total chunks: {count}")
            return count
        except Exception as e:
            logger.error(f"❌ Erreur count: {e}")
            return 0

    def get_by_source(self, source: str, limit: int = 100) -> List[Dict]:
        """
        Récupère tous les chunks d'un source (fichier).
        
        Args:
            source: Chemin du fichier
            limit: Nombre max de résultats
            
        Returns:
            Liste des chunks de cette source
        """
        try:
            collection = self.client.collections.get(self.class_name)
            results = collection.query.where(
                weaviate.classes.query.Filter.by_property("source").equal(source)
            ).with_limit(limit).with_additional(["vector"]).do()
            logger.info(f"📄 Récupéré {len(results.get('data', {}).get('Get', {}).get(self.class_name, []))} chunks de {source}")
            return results
        except Exception as e:
            logger.error(f"❌ Erreur récupération source: {e}")
            return []

    def delete_collection(self) -> bool:
        """Supprime entièrement la collection."""
        try:
            self.client.collections.delete(self.class_name)
            logger.warning(f"🗑️  Collection '{self.class_name}' supprimée")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur suppression collection: {e}")
            return False

    def get_all_chunks(self, limit: int = 1000) -> List[Dict]:
        """
        Récupère tous les chunks stockés.
        
        Args:
            limit: Nombre maximum de chunks à retourner
            
        Returns:
            Liste de tous les chunks avec leurs métadonnées
        """
        try:
            collection = self.client.collections.get(self.class_name)
            results = collection.query.fetch_objects(limit=limit)
            
            formatted_results = [
                {
                    "text": obj.properties.get("text", ""),
                    "source": obj.properties.get("source", "Unknown"),
                    "page": obj.properties.get("page"),
                    "chunk_id": obj.properties.get("chunk_id"),
                    "chunk_index": obj.properties.get("chunk_index"),
                    "start_token": obj.properties.get("start_token"),
                    "end_token": obj.properties.get("end_token"),
                    "uuid": obj.uuid
                }
                for obj in results.objects
            ]
            logger.info(f"📚 Récupéré {len(formatted_results)} chunks")
            return formatted_results
        except Exception as e:
            logger.error(f"❌ Erreur récupération chunks: {e}")
            return []

    def get_chunks_by_source(self) -> Dict[str, List[Dict]]:
        """
        Récupère tous les chunks groupés par source.
        
        Returns:
            Dictionnaire {source: [chunks]}
        """
        try:
            all_chunks = self.get_all_chunks()
            grouped = {}
            for chunk in all_chunks:
                source = chunk["source"]
                if source not in grouped:
                    grouped[source] = []
                grouped[source].append(chunk)
            logger.info(f"📚 Groupé {len(all_chunks)} chunks en {len(grouped)} sources")
            return grouped
        except Exception as e:
            logger.error(f"❌ Erreur groupage chunks: {e}")
            return {}

    def reset(self) -> bool:
        """Réinitialise: supprime et recrée le schéma."""
        try:
            self.delete_collection()
            self._ensure_schema()
            logger.warning(f"🔄 Collection '{self.class_name}' réinitialisée")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur reset: {e}")
            return False

    def close(self):
        """Ferme la connexion Weaviate."""
        try:
            self.client.close()
            logger.info("👋 Connexion Weaviate fermée")
        except Exception as e:
            logger.error(f"❌ Erreur fermeture: {e}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
