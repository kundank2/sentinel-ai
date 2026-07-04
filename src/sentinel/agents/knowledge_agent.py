"""
Placeholder for the Knowledge Agent.
"""
from sentinel.llm.provider import LLMProvider

class KnowledgeAgent:
    """
    (Future Implementation)
    Agent responsible for answering general knowledge questions and queries
    about the Sentinel project itself, likely using a RAG pipeline.
    """

    def __init__(self, llm_provider: LLMProvider):
        self.llm_provider = llm_provider

    async def answer(self, question: str) -> str:
        """
        Answers a question.

        This is a placeholder and is not yet implemented.
        """
        raise NotImplementedError("The KnowledgeAgent is not yet implemented.")
