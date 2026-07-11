"""Prompt Versioning Engine - Git-like version control for prompt templates."""

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4


class DeploymentStrategy(Enum):
    ALL = "all"              # 100% traffic to this version
    CANARY = "canary"        # Small percentage first
    PERCENTAGE = "percentage" # Custom percentage split
    OFF = "off"              # Disabled


@dataclass
class PromptTemplate:
    id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    description: str = ""
    project: str = ""
    current_version: int = 0
    tags: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class PromptVersion:
    id: str = field(default_factory=lambda: str(uuid4()))
    prompt_id: str = ""
    version: int = 0
    template: str = ""
    variables: list[str] = field(default_factory=list)
    model_config: dict = field(default_factory=dict)
    change_note: str = ""
    author: str = ""
    content_hash: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        if not self.content_hash:
            self.content_hash = hashlib.sha256(self.template.encode()).hexdigest()[:12]


@dataclass
class DeploymentFlag:
    prompt_id: str
    version_id: str
    strategy: DeploymentStrategy = DeploymentStrategy.OFF
    percentage: int = 100  # 0-100
    environment: str = "production"
    is_active: bool = False


@dataclass
class PromptDiff:
    version_a: int
    version_b: int
    added_lines: list[str]
    removed_lines: list[str]
    template_a: str
    template_b: str


class PromptVersioningEngine:
    """Core engine for prompt version control and deployment."""

    def __init__(self):
        self._prompts: dict[str, PromptTemplate] = {}
        self._versions: dict[str, list[PromptVersion]] = {}
        self._flags: dict[str, DeploymentFlag] = {}

    def create_prompt(self, name: str, description: str, project: str, initial_template: str, variables: list[str] | None = None) -> PromptTemplate:
        """Create a new prompt with initial version."""
        prompt = PromptTemplate(name=name, description=description, project=project, current_version=1)
        self._prompts[prompt.id] = prompt

        version = PromptVersion(
            prompt_id=prompt.id,
            version=1,
            template=initial_template,
            variables=variables or self._extract_variables(initial_template),
            change_note="Initial version",
        )
        self._versions[prompt.id] = [version]

        return prompt

    def create_version(self, prompt_id: str, template: str, change_note: str, author: str = "") -> PromptVersion:
        """Create a new version of a prompt."""
        prompt = self._prompts.get(prompt_id)
        if not prompt:
            raise ValueError(f"Prompt {prompt_id} not found")

        new_version_num = prompt.current_version + 1
        version = PromptVersion(
            prompt_id=prompt_id,
            version=new_version_num,
            template=template,
            variables=self._extract_variables(template),
            change_note=change_note,
            author=author,
        )

        self._versions.setdefault(prompt_id, []).append(version)
        prompt.current_version = new_version_num

        return version

    def get_version(self, prompt_id: str, version: int | None = None) -> Optional[PromptVersion]:
        """Get a specific version (or latest) of a prompt."""
        versions = self._versions.get(prompt_id, [])
        if not versions:
            return None

        if version is None:
            return versions[-1]

        for v in versions:
            if v.version == version:
                return v
        return None

    def diff(self, prompt_id: str, version_a: int, version_b: int) -> PromptDiff:
        """Compare two versions of a prompt."""
        va = self.get_version(prompt_id, version_a)
        vb = self.get_version(prompt_id, version_b)

        if not va or not vb:
            raise ValueError("Version not found")

        lines_a = set(va.template.splitlines())
        lines_b = set(vb.template.splitlines())

        return PromptDiff(
            version_a=version_a,
            version_b=version_b,
            added_lines=list(lines_b - lines_a),
            removed_lines=list(lines_a - lines_b),
            template_a=va.template,
            template_b=vb.template,
        )

    def rollback(self, prompt_id: str, target_version: int) -> PromptVersion:
        """Rollback to a previous version (creates a new version with old content)."""
        target = self.get_version(prompt_id, target_version)
        if not target:
            raise ValueError(f"Version {target_version} not found")

        return self.create_version(
            prompt_id=prompt_id,
            template=target.template,
            change_note=f"Rollback to version {target_version}",
        )

    def deploy(self, prompt_id: str, version_id: str, strategy: DeploymentStrategy, percentage: int = 100, environment: str = "production") -> DeploymentFlag:
        """Deploy a prompt version with a specific strategy."""
        flag = DeploymentFlag(
            prompt_id=prompt_id,
            version_id=version_id,
            strategy=strategy,
            percentage=percentage,
            environment=environment,
            is_active=True,
        )
        self._flags[f"{prompt_id}:{environment}"] = flag
        return flag

    def resolve(self, prompt_id: str, environment: str = "production") -> Optional[PromptVersion]:
        """Resolve which prompt version to serve for a given request."""
        import random

        flag = self._flags.get(f"{prompt_id}:{environment}")

        if not flag or not flag.is_active:
            # Return latest version
            return self.get_version(prompt_id)

        if flag.strategy == DeploymentStrategy.ALL:
            return self.get_version(prompt_id, None)  # Deployed version

        if flag.strategy == DeploymentStrategy.PERCENTAGE:
            if random.randint(1, 100) <= flag.percentage:
                # Serve new version
                versions = self._versions.get(prompt_id, [])
                for v in versions:
                    if v.id == flag.version_id:
                        return v
            # Serve previous version
            return self.get_version(prompt_id, self._prompts[prompt_id].current_version - 1)

        return self.get_version(prompt_id)

    def render(self, template: str, variables: dict) -> str:
        """Render a prompt template with variables."""
        result = template
        for key, value in variables.items():
            result = result.replace(f"{{{{{key}}}}}", str(value))
        return result

    def _extract_variables(self, template: str) -> list[str]:
        """Extract {{variable}} placeholders from template."""
        import re
        return re.findall(r'\{\{(\w+)\}\}', template)
