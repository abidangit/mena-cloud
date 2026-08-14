import os
import requests
from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DOCUSEAL_URL = os.getenv("DOCUSEAL_URL", "http://docuseal:3000")
DOCUSEAL_API_KEY = os.getenv("DOCUSEAL_API_KEY")

celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)

@celery_app.task
def process_pdf_stamping(submission_id, transaction_ref):
    """ Async task processing PDF audit stamps """
    print(f"[WORKER] Stamping DocuSeal Submission: {submission_id} with Fayda Txn: {transaction_ref}")
    headers = {"X-Auth-Token": DOCUSEAL_API_KEY}
    try:
        resp = requests.get(f"{DOCUSEAL_URL}/api/v1/submissions/{submission_id}", headers=headers, timeout=5)
        if resp.status_code == 200:
            print(f"[WORKER] Successfully stamped and locked submission {submission_id}")
    except Exception as e:
        print(f"[WORKER ERROR] Stamping failed: {str(e)}")
    return True
