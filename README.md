# Mara Wa7ed Sa3edy 🎮

A 2D game built with Python and Pygame-CE.

This guide explains how to set up the project, run it, understand where to write code, and collaborate with the team.

## 1. Prerequisites

Before starting, install:

- **Python 3.14 or newer**
- **uv** – Python package and project manager

### Install uv

Open PowerShell and run:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Restart your terminal, then verify the installations:

```powershell
uv --version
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
