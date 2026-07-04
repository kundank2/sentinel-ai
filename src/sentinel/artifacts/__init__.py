"""
The Artifacts package contains the data models for software artifacts
produced by the Builder Agent, such as proposed file changes.
"""
from .models import Artifact, ArtifactBundle, ArtifactAction

__all__ = ["Artifact", "ArtifactBundle", "ArtifactAction"]
