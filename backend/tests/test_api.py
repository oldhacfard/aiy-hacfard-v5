import unittest, tempfile, os
from fastapi.testclient import TestClient
from app import app, ROOT

class APIContractTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_health(self):
        r=self.client.get("/api/health")
        self.assertEqual(r.status_code,200)
        self.assertTrue(r.json()["ok"])
    def test_workspace_write_read(self):
        name="test_contract_file.txt"
        self.assertEqual(self.client.put("/api/files",json={"path":name,"content":"hello"}).status_code,200)
        self.assertEqual(self.client.get("/api/files/read",params={"path":name}).json()["content"],"hello")
        self.assertEqual(self.client.delete("/api/files",params={"path":name}).status_code,200)
    def test_path_traversal_rejected(self):
        r=self.client.put("/api/files",json={"path":"../escape.txt","content":"bad"})
        self.assertEqual(r.status_code,400)
    def test_unconfigured_provider_returns_clear_error(self):
        if os.getenv("AI_API_KEY"): self.skipTest("Provider key configured in test environment")
        r=self.client.post("/api/chat",json={"message":"hello"})
        self.assertEqual(r.status_code,503)

if __name__=="__main__": unittest.main()
