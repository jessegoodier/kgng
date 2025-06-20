"""Command-line interface for kgng."""

import argparse
import sys

from . import __version__
from .display import console, display_pods_table, display_version, interactive_nodegroup_selection
from .kubernetes import KubectlError
from .nodegroups import organize_pods_by_nodegroup


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        prog="kgng",
        description="Kubernetes Nodegroup Viewer - List pods organized by nodegroup"
    )
    
    parser.add_argument(
        "--nodegroup",
        help="Filter pods by specific nodegroup"
    )
    
    parser.add_argument(
        "--namespace", "-n",
        help="Filter pods by specific namespace"
    )
    
    parser.add_argument(
        "--prompt",
        action="store_true",
        help="Force interactive mode"
    )
    
    parser.add_argument(
        "--no-prompt",
        action="store_true",
        help="Force non-interactive mode (show all pods by default)"
    )
    
    parser.add_argument(
        "--version", "-v",
        action="store_true",
        help="Display version information"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug output"
    )
    
    return parser.parse_args()


def should_use_interactive_mode(args: argparse.Namespace) -> bool:
    """Determine if interactive mode should be used.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        True if interactive mode should be used, False otherwise
    """
    # If explicit flags are provided, respect them
    if args.prompt:
        return True
    if args.no_prompt:
        return False
    
    # If specific filters are provided, use non-interactive mode
    if args.nodegroup or args.namespace:
        return False
    
    # Default to interactive mode if stdin is a TTY
    return sys.stdin.isatty()


def main() -> None:
    """Main entry point for the CLI."""
    args = parse_args()
    
    # Handle version flag
    if args.version:
        display_version(__version__)
        return
    
    try:
        # Determine if we should use interactive mode
        interactive = should_use_interactive_mode(args)
        
        # Get nodegroup filter
        nodegroup_filter = None
        if interactive:
            nodegroup_filter = interactive_nodegroup_selection()
            # If user quits, exit gracefully
            if nodegroup_filter is None and not args.nodegroup:
                return
            # If "ALL" is selected, set to None to show all nodegroups
            if nodegroup_filter == "ALL":
                nodegroup_filter = None
        
        # Command-line nodegroup filter takes precedence
        if args.nodegroup:
            nodegroup_filter = args.nodegroup
        
        # Get pods organized by nodegroup
        pods_by_nodegroup = organize_pods_by_nodegroup(
            namespace=args.namespace,
            nodegroup_filter=nodegroup_filter
        )
        
        # Display all pods in a single table
        if not pods_by_nodegroup:
            console.print("No pods found matching the specified criteria.")
            return
        
        # Combine all pods with their nodegroup information
        all_pods = []
        for nodegroup, pods in pods_by_nodegroup.items():
            for pod in pods:
                # Add nodegroup information to each pod
                pod_with_nodegroup = pod.copy()
                pod_with_nodegroup["nodegroup"] = nodegroup
                all_pods.append(pod_with_nodegroup)
        
        # Display all pods in a single table
        display_pods_table(all_pods)
    
    except KubectlError as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        if args.debug:
            console.print_exception()
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {str(e)}")
        if args.debug:
            console.print_exception()
        sys.exit(1)


if __name__ == "__main__":
    main()

# Made with Bob
