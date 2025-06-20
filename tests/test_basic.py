"""Basic tests for the kgng package."""

import unittest

from kube_nodegroup_viewer.kubernetes import get_pod_status
from kube_nodegroup_viewer.nodegroups import get_nodegroup_for_node


class TestKubernetes(unittest.TestCase):
    """Test the kubernetes module."""

    def test_get_pod_status(self):
        """Test get_pod_status function."""
        # Test with a running pod with all containers ready
        pod = {
            "spec": {"containers": [{"name": "container1"}, {"name": "container2"}]},
            "status": {
                "phase": "Running",
                "containerStatuses": [
                    {"ready": True, "name": "container1"},
                    {"ready": True, "name": "container2"}
                ]
            }
        }
        status, ready_count = get_pod_status(pod)
        self.assertEqual(status, "Running")
        self.assertEqual(ready_count, "2/2")

        # Test with a running pod with some containers not ready
        pod = {
            "spec": {"containers": [{"name": "container1"}, {"name": "container2"}]},
            "status": {
                "phase": "Running",
                "containerStatuses": [
                    {"ready": True, "name": "container1"},
                    {"ready": False, "name": "container2"}
                ]
            }
        }
        status, ready_count = get_pod_status(pod)
        self.assertEqual(status, "Running")
        self.assertEqual(ready_count, "1/2")

        # Test with an empty pod
        pod = {}
        status, ready_count = get_pod_status(pod)
        self.assertEqual(status, "Unknown")
        self.assertEqual(ready_count, "0/0")


class TestNodegroups(unittest.TestCase):
    """Test the nodegroups module."""

    def test_get_nodegroup_for_node_aws(self):
        """Test get_nodegroup_for_node function with AWS labels."""
        # Test with AWS EKS nodegroup label
        node = {
            "metadata": {
                "name": "ip-10-0-1-100.ec2.internal",
                "labels": {
                    "eks.amazonaws.com/nodegroup": "standard-nodes"
                }
            }
        }
        nodegroup = get_nodegroup_for_node(node)
        self.assertEqual(nodegroup, "standard-nodes")

    def test_get_nodegroup_for_node_gcp(self):
        """Test get_nodegroup_for_node function with GCP labels."""
        # Test with GCP GKE nodepool label
        node = {
            "metadata": {
                "name": "gke-cluster-default-pool-abc123",
                "labels": {
                    "cloud.google.com/gke-nodepool": "default-pool"
                }
            }
        }
        nodegroup = get_nodegroup_for_node(node)
        self.assertEqual(nodegroup, "default-pool")

    def test_get_nodegroup_for_node_azure(self):
        """Test get_nodegroup_for_node function with Azure labels."""
        # Test with Azure AKS agentpool label
        node = {
            "metadata": {
                "name": "aks-nodepool1-12345678-vmss000000",
                "labels": {
                    "agentpool": "nodepool1"
                }
            }
        }
        nodegroup = get_nodegroup_for_node(node)
        self.assertEqual(nodegroup, "nodepool1")

    def test_get_nodegroup_for_node_fallback(self):
        """Test get_nodegroup_for_node function with fallback."""
        # Test fallback to node name extraction
        node = {
            "metadata": {
                "name": "worker-node-123.cluster.local",
                "labels": {}
            }
        }
        nodegroup = get_nodegroup_for_node(node)
        self.assertEqual(nodegroup, "nodegroup-worker-node-123")


if __name__ == "__main__":
    unittest.main()

# Made with Bob
