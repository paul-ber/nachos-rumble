import os
import runpy
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/check-commit-identity"
module = runpy.run_path(str(SCRIPT))
allowed, email, github = (module[k] for k in ("allowed", "EMAIL", "GITHUB"))
sha = "1" * 40


def fixture(number):
    assert number == 12
    return {
        "state": "MERGED", "baseRefName": "develop", "author": {"login": "paul-ber"},
        "mergedBy": {"login": "paul-ber"},
        "headRepository": {"nameWithOwner": "paul-ber/nachos-rumble"},
        "mergeCommit": {
            "oid": sha, "parents": {"totalCount": 1},
            "author": {"email": email, "user": {"login": "paul-ber"}},
            "committer": {"name": "GitHub", "email": github},
            "signature": {"state": "VALID", "wasSignedByGitHub": True, "isValid": True},
        },
    }


class Identities(unittest.TestCase):
    def test_ordinary_commit_works_offline(self):
        self.assertTrue(allowed(sha, email, email, "ordinary", self.fail))

    def test_no_address_only_exception(self):
        for author, committer, title in [
            (github, github, "Changes (#12)"), (github, email, "Changes (#12)"),
            (email, github, "No pull request"), (email, "other@example.invalid", "Changes (#12)"),
        ]:
            self.assertFalse(allowed(sha, author, committer, title, self.fail))

    def test_verified_squash(self):
        self.assertTrue(allowed(sha, email, github, "Changes (#12)", fixture))

    def test_wrong_or_missing_evidence(self):
        for path, replacement in [
            ("state", "OPEN"), ("baseRefName", "other"), ("author.login", "other"),
            ("headRepository.nameWithOwner", "fork/nachos-rumble"), ("mergedBy.login", "other"),
            ("mergeCommit.oid", "2" * 40), ("mergeCommit.parents.totalCount", 2),
            ("mergeCommit.author.email", github), ("mergeCommit.author.user.login", "other"),
            ("mergeCommit.committer.name", "other"), ("mergeCommit.committer.email", email),
            ("mergeCommit.signature.state", "INVALID"), ("mergeCommit.signature.isValid", False),
            ("mergeCommit.signature.wasSignedByGitHub", False), ("mergeCommit.signature", None),
            ("mergeCommit", None),
        ]:
            with self.subTest(path=path):
                pr = fixture(12)
                obj = pr
                *parts, key = path.split(".")
                for part in parts:
                    obj = obj[part]
                obj[key] = replacement
                self.assertFalse(allowed(sha, email, github, "Changes (#12)", lambda _: pr))

    def test_local_cannot_claim_github_identity(self):
        for var in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
            result = subprocess.run([SCRIPT, "--local"], cwd=ROOT, capture_output=True,
                                    env={**os.environ, var: github})
            self.assertNotEqual(result.returncode, 0)

    def test_missing_revision_fails(self):
        result = subprocess.run([SCRIPT, "--range", "missing-ref-for-test"], cwd=ROOT, capture_output=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
