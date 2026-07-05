import requests


import os

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": f"token {GITHUB_TOKEN}"
}


def get_github(username):
    if not username:
        return None

    user_url = f"https://api.github.com/users/{username}"
    repos_url = f"https://api.github.com/users/{username}/repos"

    user_res = requests.get(user_url, headers=headers)
    repo_res = requests.get(repos_url, headers=headers)

    if user_res.status_code != 200:
        return None

    user = user_res.json()
    repos = repo_res.json()

    languages = {}
    top_repos = []

    for r in repos[:10]:
        top_repos.append({
            "name": r["name"],
            "stars": r["stargazers_count"],
            "forks": r["forks_count"]
        })

        try:
            lang_data = requests.get(
                r["languages_url"], headers=headers).json()
            for k, v in lang_data.items():
                languages[k] = languages.get(k, 0) + v
        except:
            pass

    return {
        "name": user.get("name"),
        "bio": user.get("bio"),
        "followers": user.get("followers"),
        "following": user.get("following"),
        "public_repos": user.get("public_repos"),
        "top_languages": list(languages.keys()),
        "top_repos": top_repos
    }
