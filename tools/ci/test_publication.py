import subprocess
import tempfile
import unittest
from pathlib import Path

import publication as p


class PublicationTests(unittest.TestCase):
    def test_paths_contents(self):
        p.validate("docs/note.md","abc",b"public",None)
        for path in [".env","x/.env.local","docs/references/other","SHA256SUMS","backup.sql","copy.pdf"]:
            with self.assertRaises(ValueError):
                p.validate(path,"abc",b"text",None)
        with self.assertRaises(ValueError):
            p.validate("copy",next(iter(p.ORIGINALS.values())),b"",None)
        content=b"internal"
        with self.assertRaises(ValueError):
            p.validate("renamed","abc",content,p.hashlib.sha256(content).digest())
        with self.assertRaises(ValueError):
            p.validate("settings","abc",b"DJANGO_SECRET_KEY="+b"synthetic",None)

    def test_deleted_secret_in_branch_and_tag(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(["git",*args],cwd=root).decode().strip()
            git("init","-q")
            git("config","user.name","FORMA tests")
            git("config","user.email","ci@example.invalid")
            # Keep the real authorized blob set in each synthetic revision.
            for name in p.ORIGINALS:
                (root/name).parent.mkdir(parents=True,exist_ok=True)
                (root/name).write_bytes(Path(name).read_bytes())
            git("config","core.autocrlf","false")
            git("add",".")
            git("commit","-qm","base")
            (root/"sample.txt").write_text("FORMA_APP_PASSWORD="+"synthetic")
            git("add",".")
            git("commit","-qm","unsafe")
            git("rm","sample.txt")
            git("commit","-qm","clean")
            git("tag","sample")
            for target in ["HEAD","sample"]:
                head=git("rev-parse",target)
                proc=subprocess.run([p.sys.executable,str(Path(p.__file__).resolve()),"--push"],
                    cwd=root,text=True,input=f"{target} {head} refs/tags/sample {p.ZERO}\n",capture_output=True)
                self.assertIn("Blocked by publication policy",proc.stderr)
                self.assertNotIn("synthetic",proc.stderr)


if __name__=="__main__":
    unittest.main()
