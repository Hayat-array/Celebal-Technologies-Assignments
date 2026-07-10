"""
agents/evaluator.py – Trajectory evaluation and quality metrics for the agent.
Tracks every step the agent takes and computes performance metrics.
"""

from __future__ import annotations
import time
from typing import Any, Dict, List, Optional
from datetime import datetime
from utils.logger import get_logger

logger = get_logger("agents.evaluator")


class TrajectoryStep:
    """Represents a single step in the agent's execution trajectory."""

    def __init__(self, node: str, detail: str = ""):
        self.node = node
        self.detail = detail
        self.start_time = time.perf_counter()
        self.end_time: Optional[float] = None
        self.status: str = "running"
        self.timestamp = datetime.utcnow().isoformat() + "Z"

    def complete(self, status: str = "success", detail: str = ""):
        self.end_time = time.perf_counter()
        self.status = status
        if detail:
            self.detail = detail

    @property
    def duration_ms(self) -> float:
        if self.end_time is None:
            return 0.0
        return (self.end_time - self.start_time) * 1000

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node": self.node,
            "status": self.status,
            "duration_ms": round(self.duration_ms, 2),
            "detail": self.detail[:200],
            "timestamp": self.timestamp,
        }


class AgentEvaluator:
    """Evaluates agent performance by tracking trajectory and computing metrics."""

    def __init__(self):
        self._trajectory: List[TrajectoryStep] = []
        self._session_start = time.perf_counter()
        self._current_step: Optional[TrajectoryStep] = None

    def start_step(self, node: str, detail: str = "") -> TrajectoryStep:
        """Begin tracking a new trajectory step."""
        step = TrajectoryStep(node=node, detail=detail)
        self._trajectory.append(step)
        self._current_step = step
        logger.debug("▶ Step started: %s", node)
        return step

    def end_step(self, status: str = "success", detail: str = ""):
        """Complete the current trajectory step."""
        if self._current_step:
            self._current_step.complete(status=status, detail=detail)
            logger.debug(
                "✓ Step completed: %s [%s] %.1fms",
                self._current_step.node,
                status,
                self._current_step.duration_ms,
            )

    def get_trajectory(self) -> List[Dict[str, Any]]:
        """Return the full trajectory as a list of dicts."""
        return [step.to_dict() for step in self._trajectory]

    def compute_metrics(self, success: bool, response: str) -> Dict[str, Any]:
        """
        Compute evaluation metrics for the completed agent run.

        Returns a dict with:
        - total_time_ms       : end-to-end wall time
        - node_count          : number of nodes visited
        - success             : whether the agent succeeded
        - task_completion     : 1.0 if success else 0.0
        - avg_step_ms         : average time per step
        - nodes_visited       : list of node names
        - response_length     : character count of final response
        """
        total_time_ms = (time.perf_counter() - self._session_start) * 1000
        step_durations = [s.duration_ms for s in self._trajectory if s.end_time]
        failed_steps = [s for s in self._trajectory if s.status == "error"]

        metrics = {
            "total_time_ms": round(total_time_ms, 2),
            "node_count": len(self._trajectory),
            "success": success,
            "task_completion": 1.0 if success else 0.0,
            "avg_step_ms": round(
                sum(step_durations) / len(step_durations) if step_durations else 0, 2
            ),
            "nodes_visited": [s.node for s in self._trajectory],
            "failed_nodes": [s.node for s in failed_steps],
            "retry_count": sum(1 for s in self._trajectory if s.node == "retry"),
            "response_length": len(response),
            "trajectory_length": len(self._trajectory),
        }
        logger.info(
            "Metrics: time=%.0fms nodes=%d success=%s",
            metrics["total_time_ms"],
            metrics["node_count"],
            metrics["success"],
        )
        return metrics

    def reset(self):
        """Reset the evaluator for a new agent run."""
        self._trajectory = []
        self._session_start = time.perf_counter()
        self._current_step = None


# ── Module-level helpers ──────────────────────────────────────────────────────

def evaluate_response_quality(response: str, query: str) -> Dict[str, Any]:
    """
    Basic response quality checks.

    Returns a dict with quality signals:
    - is_empty        : response is empty
    - is_too_short    : fewer than 20 chars (likely an error)
    - has_error_signal: contains error keywords
    - quality_score   : 0–100 rough quality estimate
    """
    is_empty = not bool(response.strip())
    is_too_short = len(response.strip()) < 20
    error_signals = ["error", "failed", "❌", "exception", "traceback"]
    has_error = any(sig in response.lower() for sig in error_signals)

    score = 100
    if is_empty:
        score = 0
    elif is_too_short:
        score -= 50
    elif has_error:
        score -= 30

    return {
        "is_empty": is_empty,
        "is_too_short": is_too_short,
        "has_error_signal": has_error,
        "quality_score": max(0, score),
        "response_chars": len(response),
        "word_count": len(response.split()),
    }
