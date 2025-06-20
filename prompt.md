# Kubernetes Nodegroup Viewer (kgng)

## Project Overview

Create a Python CLI tool that lists Kubernetes pods organized by nodegroup across different cloud providers (AWS EKS, GCP GKE, Azure AKS). The tool should provide a user-friendly interface with both interactive and non-interactive modes, colorful output, and filtering capabilities.

## Core Features

1. **Multi-cloud support**: Detect and display nodegroups from AWS EKS, GCP GKE, and Azure AKS
2. **Interactive mode**: Display a menu of available nodegroups for selection
3. **Non-interactive mode**: Support command-line arguments for filtering and automation
4. **Rich output**: Colorful, well-formatted tables showing pod details
5. **Filtering options**: Filter by nodegroup, namespace, or both
6. **Pod status information**: Show ready status (e.g., "2/3") and container state with appropriate colors

## Technical Requirements

1. Use the `kubectl` command-line tool to retrieve cluster information
2. Parse JSON output from kubectl commands
3. Implement proper error handling for kubectl command failures
4. Use the `rich` library for colorful terminal output
5. Follow Python best practices for code organization and documentation


## Package Structure

Create a proper Python package structure for PyPI distribution:

```
kube-nodegroup-viewer/
├── README.md
├── LICENSE
├── pyproject.toml
├── src/
│   └── kube_nodegroup_viewer/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── kubernetes.py
│       ├── nodegroups.py
│       └── display.py
└── tests/
    └── test_*.py
```

## Module Breakdown

1. **cli.py**: Command-line interface using argparse
2. **kubernetes.py**: Functions to interact with Kubernetes API via kubectl
3. **nodegroups.py**: Logic for detecting and organizing pods by nodegroup
4. **display.py**: Rich table formatting and display functions

## PyPI Package Requirements

1. Create a `pyproject.toml` file with proper metadata and dependencies
2. Include a detailed README.md with installation and usage instructions
3. Add a LICENSE file (MIT or Apache 2.0 recommended)
4. Implement entry points for CLI usage
5. Include proper type hints and docstrings
6. Add unit tests for core functionality

## Command-Line Interface

The tool should support the following command-line options:

- `--nodegroup`: Filter pods by specific nodegroup
- `--namespace`: Filter pods by specific namespace
- `--prompt`: Force interactive mode
- `--no-prompt`: Force non-interactive mode (show all pods by default)
- `--version`: Display version information

## Example pyproject.toml

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "kgng"
version = "0.1.0"
description = "Kubernetes nodegroup aware CLI tool"
readme = "README.md"
requires-python = ">=3.12"
license = {file = "LICENSE"}
authors = [
    {name = "Your Name", email = "your.email@example.com"},
]
classifiers = [
    "Development Status :: 4 - Beta",
    "Environment :: Console",
    "Intended Audience :: Developers",
    "Intended Audience :: System Administrators",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Topic :: System :: Systems Administration",
    "Topic :: Utilities",
]
dependencies = [
    "rich>=10.0.0",
]

[project.urls]
Homepage = "https://github.com/yourusername/kube-nodegroup-viewer"
Issues = "https://github.com/yourusername/kube-nodegroup-viewer/issues"

[project.scripts]
kube-nodegroup-viewer = "kube_nodegroup_viewer.cli:main"
kngv = "kube_nodegroup_viewer.cli:main"  # Short alias

[tool.hatch.build.targets.wheel]
packages = ["src/kube_nodegroup_viewer"]
```

## Implementation Details

### Core Functionality

1. **Cloud Provider Detection**:
   - Implement detection of nodegroup labels for AWS EKS, GCP GKE, and Azure AKS
   - Support custom nodegroup label detection through configuration

2. **Pod Status Visualization**:
   - Show ready status as a fraction (e.g., "2/3")
   - Color-code pod states (green for Running, yellow for other states)
   - Include detailed container state information

3. **Interactive Mode**:
   - Display a numbered menu of available nodegroups
   - Allow selection by number
   - Support "all nodegroups" option
   - Provide clean exit mechanism

4. **Error Handling**:
   - Gracefully handle kubectl command failures
   - Provide helpful error messages
   - Support fallback mechanisms when certain information is unavailable

### Testing Strategy

1. Create unit tests for core functionality
2. Mock kubectl responses for testing
3. Test across different Kubernetes environments
4. Include integration tests for end-to-end functionality

## Documentation Requirements

1. **README.md**:
   - Clear installation instructions
   - Usage examples with screenshots
   - Configuration options
   - Troubleshooting section

2. **Code Documentation**:
   - Type hints for all functions
   - Docstrings following Google or NumPy style
   - Comments for complex logic

## Publishing to PyPI

1. Register an account on PyPI
2. Set up GitHub Actions for automated testing and publishing
3. Create a release workflow that:
   - Runs tests
   - Builds the package
   - Publishes to PyPI when tags are pushed

## Future Enhancements

Consider implementing these features in future versions:

1. Support for custom output formats (JSON, YAML, CSV)
2. Integration with Kubernetes Python client instead of kubectl
3. Watch mode to monitor pod changes in real-time
4. Support for additional cloud providers
5. Configuration file for persistent settings
6. Plugin system for extending functionality

// Made with Bob
