"""Errors that the runner and the model connection share."""


class PlanError(Exception):
    """The plan is unsafe or malformed. Nothing was dispatched."""


class RunnerFault(Exception):
    """The runner or its isolation failed. The trial says nothing about the candidate."""


class ShellGone(Exception):
    """The program that runs commands inside the container stopped answering correctly."""
