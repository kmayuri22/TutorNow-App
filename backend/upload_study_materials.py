"""
Auto-uploads all generated study PDFs to TutorNow RAG knowledge base.
Run after backend is live: python upload_study_materials.py
"""

import requests
from pathlib import Path

BASE_URL      = "https://tutornow-backend-z3mh.onrender.com"
ADMIN_EMAIL   = "admin@tutornow.com"
ADMIN_PASSWORD = "Admin@TutorNow2024!"
MATERIALS_DIR  = Path("study_materials")

UPLOADS = [
    ("mathematics.pdf",      "Mathematics",      "TutorNow Mathematics Study Guide"),
    ("physics.pdf",          "Physics",          "TutorNow Physics Study Guide"),
    ("chemistry.pdf",        "Chemistry",        "TutorNow Chemistry Study Guide"),
    ("computer_science.pdf", "Computer Science", "TutorNow Computer Science Study Guide"),
    ("java.pdf",             "Java",             "TutorNow Java Programming Study Guide"),
    ("python.pdf",           "Python",           "TutorNow Python Programming Study Guide"),
    ("c_programming.pdf",    "C Programming",    "TutorNow C Programming Study Guide"),
    ("data_structures.pdf",  "Data Structures",  "TutorNow Data Structures Study Guide"),
]

def main():
    print("=" * 60)
    print("TutorNow RAG Knowledge Base – Auto Upload")
    print("=" * 60)

    # Login as admin
    print(f"\n1. Logging in as admin ({ADMIN_EMAIL})...")
    resp = requests.post(f"{BASE_URL}/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    if resp.status_code != 200:
        print(f"❌ Login failed: {resp.status_code} – {resp.text}")
        return
    token = resp.json().get("access_token")
    print(f"✅ Login successful!")

    headers = {"Authorization": f"Bearer {token}"}

    # Upload each PDF
    print(f"\n2. Uploading {len(UPLOADS)} study materials...\n")
    success = 0
    for filename, subject, doc_name in UPLOADS:
        pdf_path = MATERIALS_DIR / filename
        if not pdf_path.exists():
            print(f"  ⚠️  Skipped (file not found): {filename}")
            continue
        with open(pdf_path, "rb") as f:
            files = {"file": (filename, f, "application/pdf")}
            data  = {"subject": subject, "document_name": doc_name}
            r = requests.post(f"{BASE_URL}/api/rag/admin/upload", headers=headers, files=files, data=data, timeout=120)
        if r.status_code == 200:
            chunks = r.json().get("chunk_count", "?")
            print(f"  ✅ {doc_name} → {chunks} chunks indexed")
            success += 1
        else:
            print(f"  ❌ {doc_name}: {r.status_code} – {r.text[:120]}")

    print(f"\n{'='*60}")
    print(f"✅ Uploaded {success}/{len(UPLOADS)} documents successfully!")
    print(f"\nStudents can now ask questions from:")
    for _, subject, _ in UPLOADS[:success]:
        print(f"  📚 {subject}")

if __name__ == "__main__":
    main()
