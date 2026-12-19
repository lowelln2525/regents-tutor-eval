# Setup on Windows

This gets the project running on your computer and makes your first call to Claude. Follow the steps in order.

## 1. Create the repo in GitHub Desktop

1. Install GitHub Desktop from desktop.github.com and sign in with your GitHub account.
2. Choose **File > New repository** and fill in:
    - **Name:** `regents-tutor-eval`
    - **Initialize this repository with a README:** checked
    - **Git ignore:** Python
    - **License:** MIT License
3. Click **Create repository**, then **Publish repository**. Uncheck **Keep this code private**, then click **Publish repository**.

## 2. Add the starter files

1. Right-click the starter kit zip and choose **Extract All**.
2. Open the extracted `starter-kit` folder, select everything inside it, and copy it.
3. In GitHub Desktop, choose **Repository > Show in Explorer**. Paste the files there. When Windows asks, replace the existing README.md.

## 3. Open the project in VS Code

1. Install VS Code from code.visualstudio.com. When it opens, install the **Python** extension from Microsoft.
2. In GitHub Desktop, choose **Repository > Open in Visual Studio Code**.
3. In VS Code, choose **Terminal > New Terminal**. Click the small arrow next to **+** at the right of the terminal and choose **Command Prompt**.

Type each command below into that terminal and press Enter.

## 4. Check Python

```
py --version
```

You need **Python 3.10 or newer**. If `py` isn't recognized, use `python` instead of `py` in the next step. If your version is older than 3.10, install the newest Python from python.org (check **Add python.exe to PATH** in the installer), close VS Code, and open it again.

## 5. Create a private Python space for this project

```
py -m venv .venv
.venv\Scripts\activate
```

Your prompt now starts with `(.venv)`. Run the second line again each time you open a new terminal. If VS Code asks whether to use the new environment for this folder, click **Yes**.

## 6. Install the packages

```
pip install -r requirements.txt
```

## 7. Add your API key

```
copy .env.example .env
```

Open `.env` in VS Code (left sidebar), paste your key right after `ANTHROPIC_API_KEY=`, with no spaces or quotes, and save.

## 8. Test, then make your first real call

Free test with a stand-in, no key used:

```
python src\hello_claude.py --dry-run
```

Real call to Claude (costs a fraction of a cent):

```
python src\hello_claude.py
```

Then open `src\hello_claude.py`, change the `MESSAGE` line to your own question, save, and run the real call again.

## 9. Commit and push

1. Go back to GitHub Desktop and look at the **Changes** list on the left.
2. Check that **`.env` is not in the list** and nothing from `.venv` is in the list. If either appears, stop and ask Claude before going further.
3. Type a summary such as `Add starter kit and first Claude call`, click **Commit to main**, then click **Push origin**.

## If something goes wrong

Copy the full error message from the terminal, or take a screenshot, and send it to Claude.
