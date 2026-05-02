# How to Run AI Placement Copilot from Terminal

Follow these exact steps to run the project for your professor. **Note:** On Windows, it is best to use **PowerShell** or **Command Prompt**.

### Step 1: Open Terminal and Navigate to Project
Open your terminal and ensure you are in the project root directory:
```powershell
cd c:\Projects\Antigravity\AI_Placement_Copilot
```

### Step 2: Activate Virtual Environment (Recommended)
If you have a virtual environment folder named `venv`, activate it first:
```powershell
.\venv\Scripts\activate
```

### Step 3: Set PYTHONPATH
This is the most common reason the project doesn't run. You must tell Python to look in the current folder for the `backend` module.

**In PowerShell:**
```powershell
$env:PYTHONPATH="."
```

**In Command Prompt (CMD):**
```cmd
set PYTHONPATH=.
```

### Step 4: Run the Backend Server
Open a **new terminal tab** and run:
```powershell
$env:PYTHONPATH="."
python -m uvicorn backend.server:app --port 8000 --reload
```
*Wait until you see "Uvicorn running on http://0.0.0.0:8000"*

### Step 5: Run the Streamlit Frontend
In **another terminal tab** (keep the backend terminal running), run:
```powershell
$env:PYTHONPATH="."
streamlit run frontend/streamlit_app.py
```

---

## Troubleshooting common errors

| Error | Solution |
| :--- | :--- |
| **ModuleNotFoundError: No module named 'backend'** | You missed **Step 3**. Run `$env:PYTHONPATH="."` in your terminal. |
| **Command 'streamlit' not found** | Run `pip install streamlit`. |
| **Port 8000 already in use** | The server is likely already running in another window. Close that window or restart your computer. |
| **Environment Variable Error** | Make sure your [.env](file:///c:/Projects/Antigravity/AI_Placement_Copilot/.env) file is present in the `AI_Placement_Copilot` folder. |

### Pro-Tip for Presentation:
If you want to run it with **just one command**, you can try this shortcut (PowerShell):
```powershell
$env:PYTHONPATH="."; streamlit run frontend/streamlit_app.py
```
*(The Streamlit app is designed to import the agents directly, so you might not even need the Backend server running if you only use the Streamlit interface!)*
