"""Logic for detecting and organizing pods by nodegroup."""

from typing import Any, Dict, List, Optional

from .kubernetes import get_node_for_pod, get_nodes, get_pods

# Cloud provider specific nodegroup label keys
NODEGROUP_LABELS = {
    "aws": [
        "eks.amazonaws.com/nodegroup",
        "alpha.eksctl.io/nodegroup-name"
    ],
    "gcp": [
        "cloud.google.com/gke-nodepool"
    ],
    "azure": [
        "agentpool",
        "kubernetes.azure.com/agentpool"
    ],
    # Generic fallback labels
    "generic": [
        "kubernetes.io/nodegroup",
        "nodegroup"
    ]
}


def get_nodegroup_for_node(node: Dict[str, Any]) -> str:
    """Determine the nodegroup for a node based on its labels.
    
    Args:
        node: Node object from Kubernetes API
        
    Returns:
        Nodegroup name or "unknown-nodegroup" if not found
    """
    labels = node.get("metadata", {}).get("labels", {})
    
    # Check all cloud providers
    for provider, label_keys in NODEGROUP_LABELS.items():
        for label_key in label_keys:
            if label_key in labels:
                return labels[label_key]
    
    # Fallback: use node name as nodegroup if no labels match
    node_name = node.get("metadata", {}).get("name", "unknown-node")
    
    # Try to extract nodegroup from node name (common pattern in some clusters)
    # Example: ip-10-0-1-100.ec2.internal might be part of a nodegroup
    parts = node_name.split(".")
    if len(parts) > 1:
        return f"nodegroup-{parts[0]}"
    
    return "unknown-nodegroup"


def get_all_nodegroups() -> Dict[str, Dict[str, Any]]:
    """Get all nodegroups in the cluster with their nodes.
    
    Returns:
        Dictionary mapping nodegroup names to info about the nodegroup
    """
    nodes = get_nodes()
    nodegroups: Dict[str, Dict[str, Any]] = {}
    
    for node in nodes:
        node_name = node.get("metadata", {}).get("name", "unknown")
        nodegroup = get_nodegroup_for_node(node)
        
        if nodegroup not in nodegroups:
            nodegroups[nodegroup] = {
                "name": nodegroup,
                "nodes": [],
                "node_names": set()
            }
        
        nodegroups[nodegroup]["nodes"].append(node)
        nodegroups[nodegroup]["node_names"].add(node_name)
    
    return nodegroups


def organize_pods_by_nodegroup(
    namespace: Optional[str] = None,
    nodegroup_filter: Optional[str] = None
) -> Dict[str, List[Dict[str, Any]]]:
    """Organize pods by nodegroup.
    
    Args:
        namespace: Optional namespace to filter pods
        nodegroup_filter: Optional nodegroup name to filter by
        
    Returns:
        Dictionary mapping nodegroup names to lists of pods
    """
    # Get all nodegroups and their nodes
    nodegroups = get_all_nodegroups()
    
    # Filter nodegroups if requested
    if nodegroup_filter == "ALL":
        # Special value to show all nodegroups
        filtered_nodegroups = nodegroups
    elif nodegroup_filter and nodegroup_filter in nodegroups:
        filtered_nodegroups = {nodegroup_filter: nodegroups[nodegroup_filter]}
    else:
        filtered_nodegroups = nodegroups
    
    # Get all pods
    pods = get_pods(namespace)
    
    # Organize pods by nodegroup
    pods_by_nodegroup: Dict[str, List[Dict[str, Any]]] = {
        ng_name: [] for ng_name in filtered_nodegroups
    }

    # Build a direct lookup table once to avoid nested iteration over every
    # nodegroup for every pod.
    node_to_nodegroup = {
        node_name: ng_name
        for ng_name, ng_info in filtered_nodegroups.items()
        for node_name in ng_info["node_names"]
    }

    for pod in pods:
        node_name = get_node_for_pod(pod)
        nodegroup = node_to_nodegroup.get(node_name)
        if nodegroup:
            pods_by_nodegroup[nodegroup].append(pod)

    return pods_by_nodegroup


def get_nodegroup_stats() -> Dict[str, int]:
    """Get statistics about pods in each nodegroup.
    
    Returns:
        Dictionary mapping nodegroup names to pod counts
    """
    pods_by_nodegroup = organize_pods_by_nodegroup()
    return {ng: len(pods) for ng, pods in pods_by_nodegroup.items()}

# Made with Bob
