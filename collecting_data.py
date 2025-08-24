from github import Github
import json
import os

# Initialize GitHub API client
token = ""  # Replace with your token
g = Github(token)

# Repository and file settings
repo_name = "numpy/numpy"
data_file = "github_data.json"
edges_file = "preprocessed_edges.json"

# Fetch and save commit data
def fetch_and_save_commits(repo):
    commits = repo.get_commits()[:500]  # 500 commits for ~500 nodes
    commit_data = []
    for commit in commits:
        author = commit.author
        if author is None:
            print(f"Skipping commit with no author: {commit.sha}")
            continue
        files = [file.filename for file in commit.files]
        print(f"Commit by {author.login}: {len(files)} files")  # Debug
        commit_data.append({"author": author.login, "files": files})
    return commit_data

# Fetch and save pull request data (include comments as fallback)
def fetch_and_save_pulls(repo):
    pulls = list(repo.get_pulls(state="all")[:500])  # Convert to list, limit to 500
    pull_data = []
    for i, pr in enumerate(pulls):
        author = pr.user.login
        reviewers = [review.user.login for review in pr.get_reviews() if review.user]
        # Fallback: Use PR comments if no reviewers
        if not reviewers:
            comments = pr.get_comments()
            reviewers = [comment.user.login for comment in comments if comment.user and comment.user.login != author]
        print(f"PR {i+1}/{len(pulls)} by {author} with {len(reviewers)} reviewers/comments")  # Debug
        pull_data.append({"author": author, "reviewers": reviewers})
    return pull_data

# Main data collection
if os.path.exists(data_file):
    print(f"Data already exists in {data_file}, skipping fetch.")
else:
    print(f"Fetching data from {repo_name}...")
    repo = g.get_repo(repo_name)
    data = {
        "commits": fetch_and_save_commits(repo),
        "pulls": fetch_and_save_pulls(repo)
    }
    with open(data_file, "w") as f:
        json.dump(data, f)
    print(f"Data saved to {data_file}")

# Preprocessing for network
with open(data_file, "r") as f:
    data = json.load(f)

# Commit-based co-authorship edges
co_authorship = {}
for i, commit in enumerate(data["commits"]):
    author = commit["author"]
    files = set(commit["files"])
    co_authorship[author] = set()
    for other_commit in data["commits"][i+1:]:
        if other_commit["author"] != author and files & set(other_commit["files"]):
            co_authorship[author].add(other_commit["author"])
            print(f"Co-authorship edge: {author} - {other_commit['author']}")  # Debug

# Pull request reviewer edges
pull_edges = []
for pr in data["pulls"]:
    author = pr["author"]
    for reviewer in pr["reviewers"]:
        if reviewer != author:
            pull_edges.append((author, reviewer))
            print(f"Pull edge: {author} - {reviewer}")  # Debug

# Convert sets to lists for JSON serialization
co_authorship_serializable = {author: list(collaborators) for author, collaborators in co_authorship.items()}

# Save preprocessed edges
with open(edges_file, "w") as f:
    json.dump({"co_authorship": co_authorship_serializable, "pull_edges": pull_edges}, f)
print(f"Preprocessed edges saved to {edges_file}")