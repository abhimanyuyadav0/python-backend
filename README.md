
### Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd analytics_platform
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 5001
```

3. **Install dependencies**
```bash
pip freeze > requirements.txt
pip install -r requirements.txt
```

4. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your database credentials
```
