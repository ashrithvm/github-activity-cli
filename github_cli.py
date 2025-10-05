import json
import sys
import urllib.request
import urllib.error


def fetch_github_activity(username):
    url=f"https://api.github.com/users/{username}/events"
    try:
        req=urllib.request.Request(url,headers={'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
        with urllib.request.urlopen(req,timeout=10) as response:
            if response.status!=200:
                print(f"Error: Recieved status code {response.status}")
                sys.exit(1)
            data=response.read()
            return json.loads(data)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"Error: User '{username}' not found")
        elif e.code == 403:
            print("Error: API rate limit exceeded. Try again later.")
        else:
            print(f"Error: HTTP {e.code} - {e.reason}")
            sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Error: Network error - {e.reason}")
        sys.exit(1)
    except json.JSONDecodeError:
        print("Error: Failed to parse API response")
        sys.exit(1)

def format_event(event):
    """Format a single event for display"""
    event_type = event.get('type', 'Unknown')
    repo_name = event.get('repo', {}).get('name', 'unknown')

    if event_type == 'PushEvent':
        commits = event.get('payload', {}).get('size', 0)
        return f"- Pushed {commits} commit(s) to {repo_name}"

    elif event_type == 'IssuesEvent':
        action = event.get('payload', {}).get('action', 'unknown')
        return f"- {action.capitalize()} an issue in {repo_name}"

    elif event_type == 'WatchEvent':
        return f"- Starred {repo_name}"

    elif event_type == 'ForkEvent':
        return f"- Forked {repo_name}"

    elif event_type == 'CreateEvent':
        ref_type = event.get('payload', {}).get('ref_type', 'repository')
        return f"- Created {ref_type} in {repo_name}"

    elif event_type == 'PullRequestEvent':
        action = event.get('payload', {}).get('action', 'unknown')
        return f"- {action.capitalize()} a pull request in {repo_name}"

    elif event_type == 'IssueCommentEvent':
        return f"- Commented on an issue in {repo_name}"

    elif event_type == 'DeleteEvent':
        ref_type = event.get('payload', {}).get('ref_type', 'branch')
        return f"- Deleted {ref_type} in {repo_name}"

    else:
        return f"- {event_type.replace('Event', '')} in {repo_name}"

def display_activity(events):
    if not events:
        print("No recent activity found")
        return
    print("Output:")
    for event in events[:5]:
        formatted=format_event(event)
        print(formatted)

def main():
    if len(sys.argv)!=2:
        print("Usage: github-cli <username>")
        sys.exit(1)
    username=sys.argv[1]
    events=fetch_github_activity(username)
    display_activity(events)

if __name__=='__main__':
    main()