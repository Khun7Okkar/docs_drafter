from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List


@CrewBase
class DocsDrafter():
    """DocsDrafter crew — Resume & Cover Letter Pipeline (mini-crew factory)"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # ── Agents ─────────────────────────────────────────────

    @agent
    def resume_tailor(self) -> Agent:
        return Agent(
            config=self.agents_config['resume_tailor'],  # type: ignore[index]
            verbose=True,
        )

    @agent
    def resume_critic(self) -> Agent:
        return Agent(
            config=self.agents_config['resume_critic'],  # type: ignore[index]
            verbose=True,
        )

    @agent
    def cover_letter_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['cover_letter_writer'],  # type: ignore[index]
            verbose=True,
        )

    @agent
    def cover_letter_critic(self) -> Agent:
        return Agent(
            config=self.agents_config['cover_letter_critic'],  # type: ignore[index]
            verbose=True,
        )

    # ── Tasks ─────────────────────────────────────────────

    @task
    def resume_drafting_task(self) -> Task:
        return Task(
            config=self.tasks_config['resume_drafting_task'],  # type: ignore[index]
        )

    @task
    def resume_audit_task(self) -> Task:
        return Task(
            config=self.tasks_config['resume_audit_task'],  # type: ignore[index]
        )

    @task
    def resume_revision_task(self) -> Task:
        return Task(
            config=self.tasks_config['resume_revision_task'],  # type: ignore[index]
        )

    @task
    def cover_letter_drafting_task(self) -> Task:
        return Task(
            config=self.tasks_config['cover_letter_drafting_task'],  # type: ignore[index]
        )

    @task
    def cover_letter_audit_task(self) -> Task:
        return Task(
            config=self.tasks_config['cover_letter_audit_task'],  # type: ignore[index]
        )

    @task
    def cover_letter_revision_task(self) -> Task:
        return Task(
            config=self.tasks_config['cover_letter_revision_task'],  # type: ignore[index]
        )

    # ── Mini-Crew Factories ──────────────────────────────
    # Each returns a Crew that can be kicked off independently by the Flow.

    def resume_writing_crew(self) -> Crew:
        """Single-task crew: draft a tailored resume."""
        return Crew(
            agents=[self.resume_tailor()],
            tasks=[self.resume_drafting_task()],
            process=Process.sequential,
            verbose=True,
        )

    def resume_audit_crew(self) -> Crew:
        """Single-task crew: audit the tailored resume."""
        return Crew(
            agents=[self.resume_critic()],
            tasks=[self.resume_audit_task()],
            process=Process.sequential,
            verbose=True,
        )

    def resume_revision_crew(self) -> Crew:
        """Single-task crew: revise resume based on auditor feedback."""
        return Crew(
            agents=[self.resume_tailor()],
            tasks=[self.resume_revision_task()],
            process=Process.sequential,
            verbose=True,
        )

    def cover_letter_writing_crew(self) -> Crew:
        """Single-task crew: draft a cover letter."""
        return Crew(
            agents=[self.cover_letter_writer()],
            tasks=[self.cover_letter_drafting_task()],
            process=Process.sequential,
            verbose=True,
        )

    def cover_letter_audit_crew(self) -> Crew:
        """Single-task crew: audit the cover letter."""
        return Crew(
            agents=[self.cover_letter_critic()],
            tasks=[self.cover_letter_audit_task()],
            process=Process.sequential,
            verbose=True,
        )

    def cover_letter_revision_crew(self) -> Crew:
        """Single-task crew: revise cover letter based on editor feedback."""
        return Crew(
            agents=[self.cover_letter_writer()],
            tasks=[self.cover_letter_revision_task()],
            process=Process.sequential,
            verbose=True,
        )

    # ── Legacy crew() kept for backward compat ───────────

    @crew
    def crew(self) -> Crew:
        """Creates the DocsDrafter crew (legacy — use the Flow instead)"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
