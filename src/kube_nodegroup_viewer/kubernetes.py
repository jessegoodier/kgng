"""Functions to interact with Kubernetes API via kubectl."""

import json
import subprocess
from typing import Any, Dict, List, Optional, Tuple


class KubectlError(Exception):
    """Exception raised when kubectl command fails."""
    pass


def run_kubectl_command(command: List[str]) -> str:
    """Run a kubectl command and return the output.
    
    Args:
        command: List of command parts to pass to kubectl
        
    Returns:
        String output from the command
        
    Raises:
        KubectlError: If the kubectl command fails
    """
    try:
        result = subprocess.run(
            ["kubectl"] + command,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        raise KubectlError(f"kubectl command failed: {e.stderr}") from e


def get_nodes() -> List[Dict[str, Any]]:
    """Get all nodes in the cluster.
    
    Returns:
        List of node objects
    """
    output = run_kubectl_command(["get", "nodes", "-o", "json"])
    nodes_data = json.loads(output)
    return nodes_data.get("items", [])


def get_pods(namespace: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get all pods in the cluster or in a specific namespace.
    
    Args:
        namespace: Optional namespace to filter pods
        
    Returns:
        List of pod objects
    """
    cmd = ["get", "pods"]
    
    if namespace:
        cmd.extend(["-n", namespace])
    else:
        cmd.append("--all-namespaces")
        
    cmd.extend(["-o", "json"])
    
    output = run_kubectl_command(cmd)
    pods_data = json.loads(output)
    return pods_data.get("items", [])


def get_pod_status(pod: Dict[str, Any]) -> Tuple[str, str]:
    """Extract status and ready count from a pod object.
    
    Args:
        pod: Pod object from Kubernetes API
        
    Returns:
        Tuple of (status, ready_count)
    """
    status = pod.get("status", {}).get("phase", "Unknown")
    
    # Calculate ready containers
    containers = pod.get("spec", {}).get("containers", [])
    total_containers = len(containers)
    
    if total_containers == 0:
        return status, "0/0"
    
    ready_containers = 0
    container_statuses = pod.get("status", {}).get("containerStatuses", [])
    
    for container_status in container_statuses:
        if container_status.get("ready", False):
            ready_containers += 1
    
    ready_count = f"{ready_containers}/{total_containers}"
    
    return status, ready_count


def get_node_for_pod(pod: Dict[str, Any]) -> str:
    """Get the node name for a pod.
    
    Args:
        pod: Pod object from Kubernetes API
        
    Returns:
        Node name
    """
    return pod.get("spec", {}).get("nodeName", "Unknown")

# Made with Bob
