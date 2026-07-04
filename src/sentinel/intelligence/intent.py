"""
Intent Classifier for user objectives.
"""
from .models import Intent, Capability, ClassifiedIntent

class IntentClassifier:
    """
    Classifies the user's intent based on their text objective.
    """

    def __init__(self):
        # In a future version, this would be replaced by a sophisticated LLM-based classifier.
        # For now, we use a simple keyword-based approach.
        self.intent_keywords = {
            Intent.ENGINEERING_TASK: ["create", "implement", "refactor", "build", "add", "fix", "modify"],
            Intent.REPOSITORY_QUERY: ["find", "where is", "show me", "list all"],
            Intent.ARCHITECTURE_QUERY: ["validate architecture", "check dependencies", "layer violation"],
            Intent.GENERAL_KNOWLEDGE: ["what is", "who is", "explain"],
        }
        self.intent_capability_map = {
            Intent.ENGINEERING_TASK: Capability.PLAN,
            Intent.REPOSITORY_QUERY: Capability.REPOSITORY_SEARCH,
            Intent.ARCHITECTURE_QUERY: Capability.ARCHITECTURE_VALIDATE,
            Intent.GENERAL_KNOWLEDGE: Capability.KNOWLEDGE_QUERY,
        }

    def classify(self, objective: str) -> ClassifiedIntent:
        """
        Classifies the given objective into an intent.

        Args:
            objective: The raw user input string.

        Returns:
            A ClassifiedIntent object with the determined intent and required capability.
        """
        objective_lower = objective.lower()
        for intent, keywords in self.intent_keywords.items():
            if any(keyword in objective_lower for keyword in keywords):
                return ClassifiedIntent(
                    user_objective=objective,
                    intent=intent,
                    required_capability=self.intent_capability_map.get(intent)
                )
        
        return ClassifiedIntent(
            user_objective=objective,
            intent=Intent.UNKNOWN,
            required_capability=None
        )
