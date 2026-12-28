from database import Database

def test_user_login_and_run(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.create_user_if_missing("tester", "safe-test-password")
    user = db.login("tester", "safe-test-password")
    assert user
    assert db.login("tester", "wrong") is None
    run_id = db.save_run(user["id"], "in.png", "out.png",
        [{"class_name":"animal","confidence":0.9,"bbox":[1,2,3,4]}], "REVIEW_REQUIRED")
    assert run_id > 0
    assert db.history(user["id"])[0]["status"] == "REVIEW_REQUIRED"
