"""Quick relevance test for RAG — run after upload_study_materials.py"""
import requests

BASE = "https://tutornow-backend-z3mh.onrender.com"
r = requests.post(BASE+"/api/auth/login", json={"email":"admin@tutornow.com","password":"Admin@TutorNow2024!"}, timeout=30)
h = {"Authorization": "Bearer " + r.json()["access_token"]}

s = requests.get(BASE+"/api/rag/status", headers=h, timeout=30).json()
print(f"Chunks in DB: {s['document_count']}\n")

tests = [
    ("what is chatgpt",             False),
    ("what are ai tools",           False),
    ("who invented the internet",   False),
    ("what is python function",     True),
    ("explain binary search tree",  True),
    ("newtons second law",          True),
    ("quadratic formula",           True),
    ("pointer in C programming",    True),
    ("sorting algorithms",          True),
    ("inheritance in java",         True),
    ("photosynthesis",              False),  # biology - not in our books
]

passed = 0
for q, should_find in tests:
    res = requests.post(BASE+"/api/rag/ask", headers=h, json={"question": q}, timeout=30)
    d   = res.json()
    from_kb = d.get("from_kb", False)
    ans     = d.get("answer","")[:100]
    ok  = (from_kb == should_find)
    if ok:
        passed += 1
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {q}")
    print(f"       from_kb={from_kb} expected={should_find}")
    print(f"       {ans}\n")

print(f"Result: {passed}/{len(tests)} passed")
