# Collaboration Networks in Open-Source Software Development

## Project Overview

This project analyzes the collaboration network in the **numpy/numpy** GitHub repository, which is widely used for numerical computation. It aims to understand how contributors collaborate through co-authorship and reviews in pull requests to identify key contributors, communities, and overall network characteristics.

The collaboration network is analyzed using **NetworkX**, and the data is collected using the **GitHub API** with the **PyGithub** Python library. The project identifies influential contributors, clusters of cooperation on specific files, and simulates the robustness of the network by removing key contributors.

## Hypothesis

This study hypothesizes that the collaboration network in the numpy/numpy repository is **scale-free**. This means a small group of participants (hubs) binds different parts of the network together, facilitating the flow of information and cooperation across the project.

### Objectives:
- Explore the overall network structure using common network metrics (degree, centrality).
- Identify the most influential contributors and hubs.
- Investigate clusters of collaboration within specific files or modules.
- Simulate the network's robustness by removing key contributors.

## Tools & Libraries Used

- **Python**: The primary language used for data collection and analysis.
- **PyGithub**: A Python library used for interacting with the GitHub API.
- **NetworkX**: A library used for constructing and analyzing the collaboration network.
- **Matplotlib**: Used for generating visualizations, such as degree distributions and network graphs.

## Installation

### Prerequisites

Make sure you have Python 3.6+ installed. Additionally, you need to install the following dependencies:

```bash
pip install PyGithub
pip install networkx
pip install matplotlib
