# Soft Serve Scheduler

Random project for our Operating Systems course.

## Getting Started

### What you need

- [Python](https://www.python.org/downloads/), version 3.12 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/), where it installs PySide6 and pandas
- [Roboto](https://fonts.google.com/specimen/Roboto) font (optional)

### Launching the app

After cloning the repository, open a terminal in its folder and run:

```sh
uv sync
uv run soft-serve-scheduler
```

The first command sets up a private `.venv` folder for the project and installs the dependencies there,
leaving your system Python untouched. Repeat it only when the dependencies change. After that, the second
command is all you need.

### Using pip instead

If you'd rather not install uv, a plain virtual environment works too:

```sh
python -m venv .venv
.venv\Scripts\activate        # on Windows
source .venv/bin/activate     # on macOS or Linux
pip install -e .
soft-serve-scheduler
```

## Disclaimer

If you have doubts about this project's authenticity or suspect plagiarism, please note that I am its
original author. For privacy reasons, I won't share any personal information here, so please reach out
to me by e-mail available on GitHub if you need any clarification.
