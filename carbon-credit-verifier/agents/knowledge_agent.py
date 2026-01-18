import chromadb
from chromadb.config import Settings
import os
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

class KnowledgeAgent:
    """The 'Gaia' Climate Agent. Manages vector storage and RAG-based R&D."""
    
    def __init__(self, db_path="./chroma_db"):
        self.db_path = db_path
        # Using a local, free embedding model by default
        self.embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        
        self.client = chromadb.PersistentClient(path=self.db_path)
        self.collection_name = "climate_reports"
        
        # Initialize LangChain Chroma wrapper
        self.vector_store = Chroma(
            client=self.client,
            collection_name=self.collection_name,
            embedding_function=self.embeddings
        )

    def add_report_to_knowledge_base(self, report_json):
        """Indexes a verification report into the vector database."""
        # Convert report to a searchable string
        content = f"""
        Project: {report_json.get('project_name')} ({report_json.get('project_id')})
        Summary: {report_json.get('summary')}
        Confidence: {report_json.get('confidence_score')}%
        Flags: {json.dumps(report_json.get('flags'))}
        Satellite Findings: {json.dumps(report_json.get('satellite_findings'))}
        Methodology: {json.dumps(report_json.get('methodology_results'))}
        """
        
        # Metadata for filtering
        metadata = {
            "project_id": report_json.get('project_id'),
            "registry": report_json.get('evidence', [None])[0].split(': ')[1] if report_json.get('evidence') else "Unknown",
            "timestamp": report_json.get('timestamp')
        }
        
        # Add to vector store
        self.vector_store.add_texts(
            texts=[content],
            metadatas=[metadata],
            ids=[report_json.get('project_id')]
        )
        print(f"[DEBUG] Gaia: Indexed report for {report_json.get('project_id')}")

    def query_knowledge(self, query, llm=None):
        """Searches the vector base and uses an optional LLM to provide answers."""
        results = self.vector_store.similarity_search(query, k=3)
        
        if not results:
            return {
                "answer": "I don't have any specific data on that yet. Should I fetch it for you?",
                "source_available": False
            }
        
        context = "\n---\n".join([doc.page_content for doc in results])
        
        if llm:
            # If user provided an LLM (LangChain object), use it for RAG
            prompt = f"""
            You are Gaia, a specialized Climate Verification Agent.
            Use the following context from our local knowledge base to answer the question.
            If the context doesn't contain the answer, say you don't know but mention what data IS available.
            
            Context:
            {context}
            
            Question: {query}
            
            Answer as a helpful climate expert:
            """
            response = llm.invoke(prompt)
            return {
                "answer": response.content if hasattr(response, 'content') else str(response),
                "source_available": True,
                "sources": [doc.metadata for doc in results]
            }
        else:
            # Fallback for no-AI mode: return a summarized context
            return {
                "answer": f"I found some information in the local database:\n\n{results[0].page_content[:500]}...",
                "source_available": True,
                "sources": [doc.metadata for doc in results]
            }

    def find_project_id_in_query(self, query):
        """Simple heuristic to check if a project ID is mentioned (e.g., VCS123)."""
        import re
        match = re.search(r'(VCS\d+|GS\d+)', query.upper())
        return match.group(0) if match else None
