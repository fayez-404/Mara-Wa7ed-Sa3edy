# Mara Wa7ed Sa3edy 🎮

A 2D game built with Python and Pygame-CE.

This guide explains how to set up the project, run it, understand where to write code, and collaborate with the team.

## 1. Prerequisites

Before starting, install:

- **Python 3.14 or newer**
- **Git**
- **uv** – Python package and project manager
- **Visual Studio Code** (recommended)

### Install uv

Open PowerShell and run:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Restart your terminal, then verify the installations:

```powershell
uv --version
git --version
```

If Python 3.14 isn't installed:

```powershell
uv python install 3.14
```

## 2. Getting Started

Follow these steps whenever you want to start working on the project.

### Step 1: Clone the repository

```powershell
git clone https://github.com/fayez-404/Mara-Wa7ed-Sa3edy.git
cd Mara-Wa7ed-Sa3edy
```

### Step 2: Set up the project

Run:

```powershell
uv sync
```

This automatically creates the virtual environment (`.venv`) and installs the project dependencies using `uv.lock`.

You don't need to install Pygame manually!

### Step 3: Start working on a new feature

**Important: Never work directly on `main`.**

First, get the latest changes:

```powershell
git switch main
git pull origin main
```

Create a new branch for your task:

```powershell
git switch -c feature/your-feature-name
```

For example:

```powershell
git switch -c feature/player-movement
```

### Step 4: Write your code

Implement your assigned feature, then save your changes.

Check which files you've modified:

```powershell
git status
```

### Step 5: Commit and push your branch

Add your changes:

```powershell
git add .
```

Commit them:

```powershell
git commit -m "Add player movement"
```

Push your branch to GitHub:

```powershell
git push -u origin feature/player-movement
```

Replace the branch name with your own.

### Step 6: Keep your branch updated

While you're working, other teammates might merge changes into `main`.

To get those changes:

```powershell
git switch main
git pull origin main
```

Return to your feature branch:

```powershell
git switch feature/player-movement
```

Merge the latest `main` into your branch:

```powershell
git merge main
```

If there are conflicts, resolve them before continuing.

### Step 7: Open a Pull Request

When your feature is ready:

1. Open the repository on GitHub.
2. Go to **Pull Requests**.
3. Click **New Pull Request**.
4. Select your feature branch as the source and `main` as the destination.
5. Describe your changes and create the Pull Request.

Your changes will be reviewed before being merged into `main`.

**That's all you need to know to start contributing!**

---

## 3. Project Structure

We use the standard Python `src` layout.

```text
Mara-Wa7ed-Sa3edy/
│
├── src/
│   └── mara_wa7ed_sa3edy/
│       ├── __init__.py
│       ├── main.py
│       │
│       ├── entities/
│       ├── ai/
│       ├── pathfinding/
│       ├── world/
│       └── utils/
│
├── assets/
│   ├── images/
│   ├── sounds/
│   └── fonts/
│
├── data/
│   └── maps/
│
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
└── README.md
```

*This is the planned organization. Some folders may be added as development progresses.*

### Where should you write your code?

| Folder / File | Purpose |
|---|---|
| `main.py` | Game initialization and main game loop |
| `entities/` | Player, enemies, and game objects |
| `ai/` | Enemy behavior, vision, chasing, and searching |
| `pathfinding/` | BFS, DFS, Dijkstra, and other algorithms |
| `world/` | Maps, collision detection, and environment |
| `utils/` | Shared helper functions |
| `assets/` | Images, sounds, and fonts |
| `data/` | Maps and external game data |

All Python code should be inside:

```text
src/mara_wa7ed_sa3edy/
```

For example, to import the Player class:

```python
from mara_wa7ed_sa3edy.entities.player import Player
```

**Important:**

- Don't put Python code inside `assets/` or `data/`.
- Don't write application code inside `.venv/`.
- Don't manually edit `uv.lock` or `pyproject.toml`.

## 4. Managing Dependencies

If you need an additional Python package, use:

```powershell
uv add package-name
```

For example:

```powershell
uv add numpy
```

After someone adds a dependency, update your environment:

```powershell
uv sync
```

Don't use `pip install` to add project dependencies.

## 5. Useful Git Commands

| Command | Purpose |
|---|---|
| `git status` | Check modified files |
| `git branch` | List local branches |
| `git switch main` | Switch to main |
| `git pull origin main` | Get latest main changes |
| `git switch -c feature/name` | Create a new branch |
| `git add .` | Stage changes |
| `git commit -m "message"` | Commit changes |
| `git push -u origin branch-name` | Push your branch |
| `git merge main` | Update your feature branch with main |

## 6. Need Help?

If you have any problems setting up the project, using Git, understanding the code structure, or anything else, **contact me directly. Don't hesitate to ask!**

We're learning and building this project together. 🎮
