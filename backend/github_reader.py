
import requests
import base64
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# --------------------------------------------------
# GITHUB API CONFIGURATION
# --------------------------------------------------

BASE_URL = "https://api.github.com"

TIMEOUT = (10, 45)

retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    status=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session = requests.Session()
session.mount("https://", adapter)

session.headers.update({
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
})


# --------------------------------------------------
# 1. GET REPOSITORY DETAILS
# --------------------------------------------------

def get_repository_details(owner, repo):

    url = f"{BASE_URL}/repos/{owner}/{repo}"

    try:
        response = session.get(url, timeout=TIMEOUT)

        if response.status_code == 200:

            data = response.json()

            return {
                "name": data["name"],
                "description": data["description"],
                "owner": data["owner"]["login"],
                "language": data["language"],
                "stars": data["stargazers_count"],
                "forks": data["forks_count"]
            }

        elif response.status_code == 404:
            return {"error": "Repository not found"}

        elif response.status_code == 403:
            return {"error": "GitHub API rate limit reached or access denied"}

        else:
            return {
                "error": f"Unable to fetch repository details. Status: {response.status_code}"
            }

    except requests.exceptions.Timeout:
        return {"error": "GitHub request timed out. Please try again."}

    except requests.exceptions.RequestException as e:
        return {"error": f"Unable to connect to GitHub: {str(e)}"}

    except (KeyError, ValueError):
        return {"error": "Invalid response received from GitHub"}


# --------------------------------------------------
# 2. GET REPOSITORY FILES
# --------------------------------------------------

def get_repository_files(owner, repo):

    try:

        # First, get repository information
        repo_url = f"{BASE_URL}/repos/{owner}/{repo}"

        repo_response = session.get(
            repo_url,
            timeout=TIMEOUT
        )

        if repo_response.status_code != 200:
            return {
                "error": f"Unable to access repository. Status: {repo_response.status_code}"
            }

        default_branch = repo_response.json()["default_branch"]

        # Get the repository's complete file tree
        tree_url = (
            f"{BASE_URL}/repos/{owner}/{repo}"
            f"/git/trees/{default_branch}?recursive=1"
        )

        tree_response = session.get(
            tree_url,
            timeout=TIMEOUT
        )

        if tree_response.status_code != 200:
            return {
                "error": f"Unable to fetch repository files. Status: {tree_response.status_code}"
            }

        tree_data = tree_response.json()

        files = []

        for item in tree_data.get("tree", []):

            if item.get("type") == "blob":

                files.append({
                    "path": item["path"],
                    "size": item.get("size", 0)
                })

        return {
            "repository": repo,
            "branch": default_branch,
            "total_files": len(files),
            "files": files[:100],
            "truncated": tree_data.get("truncated", False)
        }

    except requests.exceptions.Timeout:
        return {
            "error": "GitHub took too long to return repository files. Please try again."
        }

    except requests.exceptions.RequestException as e:
        return {
            "error": f"GitHub connection failed: {str(e)}"
        }

    except (KeyError, ValueError):
        return {
            "error": "Invalid repository data received from GitHub"
        }


# --------------------------------------------------
# 3. GET INDIVIDUAL FILE CONTENT
# --------------------------------------------------

def get_file_content(owner, repo, path):

    url = f"{BASE_URL}/repos/{owner}/{repo}/contents/{path}"

    try:

        response = session.get(
            url,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            return {
                "error": f"Unable to fetch file. Status: {response.status_code}"
            }

        data = response.json()

        if data.get("encoding") != "base64":
            return {"error": "Unsupported file encoding"}

        content = base64.b64decode(
            data["content"]
        ).decode(
            "utf-8",
            errors="replace"
        )

        return {
            "file": path,
            "content": content
        }

    except requests.exceptions.Timeout:
        return {
            "error": "File download timed out. Please try again."
        }

    except requests.exceptions.RequestException as e:
        return {
            "error": f"GitHub connection failed: {str(e)}"
        }

    except (KeyError, ValueError):
        return {
            "error": "Unable to decode file content"
        }
