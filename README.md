# Hospital-Acquired-Infections-HAI--Early-warning-System

A complete hospital-acquired infection (HAI) early warning system built with Flask, machine learning, and an interactive frontend.

## Deployment

This project is ready to host on Replit with one command.

### Replit setup (recommended)
1. Go to https://replit.com and sign in.
2. Click **Create** → **Import from GitHub**.
3. Use this repository: `https://github.com/prab18hat/HAI-Final-Year-Project.git`
4. Replit will import the files.
5. In the Replit shell, run:

```bash
pip install -r requirements.txt
```

6. Click **Run**.

### What Replit runs
The project uses `.replit` and `start.sh` to:
- train the machine learning models
- start the Flask backend on the assigned Replit port

### Local run
From the repo root:

```powershell
cd "D:\lenovo\OneDrive\Desktop\Project Final Year"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r hai_warning_system/requirements.txt
cd hai_warning_system
python train_and_setup.py
python backend/app.py
```

### API health check
Open:

```
http://127.0.0.1:5000/api/health
```

### Notes
- The project now includes the dataset and trained model files for easy hosting.
- The root `.replit` file is configured to launch the backend automatically.
