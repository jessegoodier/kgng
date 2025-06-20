"""Rich table formatting and display functions."""

from typing import Any, Dict, List, Optional

from rich import box
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from .kubernetes import get_pod_status
from .nodegroups import get_nodegroup_stats

console = Console()


def get_status_color(status: str) -> str:
    """Get color for pod status.

    Args:
        status: Pod status string

    Returns:
        Color name for rich
    """
    status_colors = {
        "Running": "green",
        "Pending": "yellow",
        "Succeeded": "blue",
        "Failed": "red",
        "Unknown": "dim",
        "Terminating": "red",
        "CrashLoopBackOff": "red",
    }

    return status_colors.get(status, "white")


def get_ready_color(ready_count: str) -> str:
    """Get color for pod ready count.

    Args:
        ready_count: Ready count string (e.g. "2/3")

    Returns:
        Color name for rich
    """
    try:
        ready, total = map(int, ready_count.split("/"))
        if ready == total:
            return "green"
        elif ready > 0:
            return "yellow"
        else:
            return "red"
    except (ValueError, AttributeError):
        return "white"


def get_nodegroup_color(nodegroup: str) -> str:
    """Get a consistent color for a nodegroup.

    Args:
        nodegroup: Nodegroup name

    Returns:
        Color name for rich
    """
    # Define a set of distinct colors for nodegroups
    colors = [
        "bright_blue", "bright_green", "bright_magenta", "bright_cyan",
        "bright_yellow","blue", "green", "magenta",
        "cyan", "yellow"
    ]

    # Use hash of nodegroup name to consistently assign a color
    color_index = hash(nodegroup) % len(colors)
    return colors[color_index]

def display_pods_table(pods: List[Dict[str, Any]]) -> None:
    """Display a table of pods with nodegroup information.

    Args:
        pods: List of pod objects with nodegroup information
    """
    if not pods:
        console.print("No pods found matching the specified criteria.")
        return

    table = Table(
        title="Kubernetes Pods by NodeGroup",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold",
        border_style="blue"
    )

    # Add columns in the requested order
    table.add_column("NodeGroup")
    table.add_column("Namespace")
    table.add_column("Pod Name")
    table.add_column("Status")
    table.add_column("Ready")
    table.add_column("Node")

    # Sort pods by nodegroup, namespace, and pod name
    sorted_pods = sorted(pods, key=lambda pod: (
        pod.get("nodegroup", "unknown"),
        pod.get("metadata", {}).get("namespace", "Unknown"),
        pod.get("metadata", {}).get("name", "Unknown")
    ))


    nodegroup_colors = {}

    # Add rows
    for pod in sorted_pods:
        nodegroup = pod.get("nodegroup", "unknown")
        name = pod.get("metadata", {}).get("name", "Unknown")
        namespace = pod.get("metadata", {}).get("namespace", "Unknown")
        status, ready_count = get_pod_status(pod)
        node = pod.get("spec", {}).get("nodeName", "Unknown")

        # Get or assign a color for this nodegroup
        if nodegroup not in nodegroup_colors:
            nodegroup_colors[nodegroup] = get_nodegroup_color(nodegroup)

        nodegroup_color = nodegroup_colors[nodegroup]
        status_color = get_status_color(status)
        ready_color = get_ready_color(ready_count)

        table.add_row(
            f"[{nodegroup_color}]{nodegroup}[/{nodegroup_color}]",
            namespace,
            name,
            f"[{status_color}]{status}[/{status_color}]",
            f"[{ready_color}]{ready_count}[/{ready_color}]",
            node
        )

    console.print(table)
    console.print()


def interactive_nodegroup_selection() -> Optional[str]:
    """Display an interactive menu to select a nodegroup.

    Returns:
        Selected nodegroup name or None if user quits
    """
    nodegroup_stats = get_nodegroup_stats()

    if not nodegroup_stats:
        console.print("No nodegroups found in the cluster.")
        return None

    # Sort nodegroups by pod count (descending)
    sorted_nodegroups = sorted(
        nodegroup_stats.items(),
        key=lambda x: x[1],
        reverse=True
    )

    console.print("[bold green]Available nodegroups:[/bold green]")
    # Add "All nodegroups" option as option 0
    total_pods = sum(nodegroup_stats.values())
    console.print(f"[bright_blue]0[/bright_blue]. All nodegroups ({total_pods} pods)")

    for i, (nodegroup, pod_count) in enumerate(sorted_nodegroups, 1):
        nodegroup_color = get_nodegroup_color(nodegroup)
        console.print(f"[{nodegroup_color}]{i}[/{nodegroup_color}]. {nodegroup} ({pod_count} pods)")

    console.print()

    # Get user selection
    valid_choices = ["0"] + [str(i) for i in range(1, len(sorted_nodegroups) + 1)]

    try:
        # Build a colorful prompt text with all available options
        prompt_parts = ["Select a nodegroup ("]
        
        # Add the "All nodegroups" option (0)
        prompt_parts.append("[bright_blue]0[/bright_blue]")
        
        # Add the nodegroup-specific options
        for i, (nodegroup, _) in enumerate(sorted_nodegroups, 1):
            nodegroup_color = get_nodegroup_color(nodegroup)
            prompt_parts.append(f"[{nodegroup_color}]{i}[/{nodegroup_color}]")
        
        # Add quit option and close parenthesis
        prompt_parts.append("[white]q[/white])")
        
        prompt_text = ", ".join(prompt_parts)
        
        choice = Prompt.ask(
            prompt_text,
            choices=valid_choices + ["q"],
            default="q"
        )

        if choice.lower() == "q":
            return None

        # Check if "All nodegroups" was selected (option 0)
        if choice == "0":
            return "ALL"  # Special value to indicate all nodegroups

        choice_idx = int(choice) - 1
        return sorted_nodegroups[choice_idx][0]

    except (KeyboardInterrupt, EOFError):
        console.print("\nExiting...")
        return None


def display_version(version: str) -> None:
    """Display version information.

    Args:
        version: Version string
    """
    console.print(f"Kubernetes Nodegroup Viewer (kgng) version {version}")

# Made with Bob
