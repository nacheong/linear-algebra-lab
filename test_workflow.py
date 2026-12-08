"""Regression tests for the local study workflow."""
import tempfile
import unittest
from pathlib import Path

from app import app, content, transaction
from questions import CONCEPT_SKILLS, METHOD_SKILLS, RECOGNITION_SKILLS
import study


class Workflow(unittest.TestCase):
    def setUp(self):
        self.work=tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        app.config.update(TESTING=True,DATABASE=Path(self.work.name)/"progress.sqlite")
        self.client=app.test_client()

    def post(self,path,**data):
        result=self.client.post("/api/"+path,json=data)
        self.assertEqual(result.status_code,200,result.get_data(as_text=True))
        return result.json

    def test_integrated_credit_and_assisted_review(self):
        for assisted in (False,True):
            for seed in range(50):
                spec=dict(key="diagonal",seed=seed,level=4,exam=False)
                _,parts=content(spec)
                if len(parts)==2:
                    break
            card=dict(id="testcard",spec=spec,mode="Topic Practice",start=study.stamp(),hints=0,equations=False,
                      revealed=False,confidence=None,seconds=None,answers=[],scratch="")
            with transaction() as state:
                state["card"]=card
            initial=self.client.get("/api/status").json["card"]
            self.assertNotIn("solutions",initial)
            self.assertEqual(initial["equation_text"],[])
            blank=[""]*len(parts)
            blocked=self.client.post("/api/card/action",json=dict(id="testcard",action="reveal",answers=blank))
            self.assertEqual(blocked.status_code,400)
            answers=[part.answer.example() for part in parts]
            if assisted:
                hint=self.post("card/action",id="testcard",action="hint",answers=answers)
                self.assertEqual(hint["hints"],1)
                self.assertEqual(len(hint["hint_text"][0]),1)
            reveal=self.post("card/action",id="testcard",action="reveal",answers=answers,confidence="confident")
            self.assertTrue(all(p["correct"] for p in reveal["solutions"]))
            self.post("card/rate",id="testcard",ratings=["correct"]*len(parts))
            dashboard=self.client.get("/api/status").json
            self.assertIn("eigenvector",dashboard["history"][-1]["inferred"])
            if assisted:
                self.assertFalse(dashboard["history"][0]["inferred"])
        state=self.client.get("/api/export").json
        self.post("import",**state)
        self.assertEqual(self.client.get("/api/export").json,state)

    def test_remediation_is_distinct_from_indirect_credit(self):
        spec=dict(key="diagonal",seed=2,level=4,exam=False)
        _,parts=content(spec)
        state=study.new_state()
        study.record(state,spec,parts,["wrong"]*len(parts),20,"confident",False,[""]*len(parts),gap="eigenvector")
        stats=study.skill_stats(state,study.now())
        self.assertTrue(stats["eigenvector"]["focus"])
        self.assertEqual(stats["eigenvector"]["inferred"],0)
        self.assertEqual(stats["diagonal"]["wrong_confident"],1)
        self.assertEqual(study.select(state,"Weakness Review")["key"],"eigenvector")

    def test_concept_review_records_only_recognition_skill(self):
        card=self.post("card/new",mode="Concept Checks")
        key=card["spec"]["key"]
        self.assertIn(key,RECOGNITION_SKILLS)
        self.assertEqual(card["spec"]["level"],1)
        self.assertNotIn("solutions",card)
        _,(part,)=content(card["spec"])
        saved=self.post("card/action",id=card["id"],action="reveal",
                        answers=[part.answer.shown()],confidence="confident")
        self.assertTrue(saved["solutions"][0]["correct"])
        self.post("card/rate",id=card["id"],ratings=["correct"])
        dashboard=self.client.get("/api/status").json
        self.assertEqual(dashboard["history"][0]["parts"][0]["skill"],key)
        self.assertEqual(dashboard["history"][0]["parts"][0]["kind"],"conceptual")
        self.assertEqual(dashboard["tested"],1)
        self.assertEqual(self.client.get("/api/export").json["progress"]["skills"][key]["conceptual_ok"],1)
        card=self.post("card/new",mode="Smart Review")
        self.assertNotIn(card["spec"]["key"],CONCEPT_SKILLS)

    def test_method_practice_explains_and_records_next_step(self):
        card=self.post("card/new",mode="Method Practice",skill="step_gram")
        self.assertIn(card["spec"]["key"],METHOD_SKILLS)
        self.assertEqual(card["spec"]["level"],3)
        self.assertNotIn("solutions",card)
        _,(part,)=content(card["spec"])
        self.assertIn(part.answer.shown(),card["parts"][0]["options"])
        revealed=self.post("card/action",id=card["id"],action="reveal",
                           answers=[part.answer.shown()],confidence="confident")
        self.assertTrue(revealed["solutions"][0]["correct"])
        self.assertTrue(revealed["solutions"][0]["steps"][0])
        self.post("card/rate",id=card["id"],ratings=["correct"])
        saved=self.client.get("/api/export").json["progress"]["skills"]
        self.assertEqual(saved["step_gram"]["conceptual_ok"],1)
        self.assertNotIn("gram",saved)
        self.assertIn(study.select(study.new_state(),"Method Practice")["key"],METHOD_SKILLS)

    def test_equations_and_exam_submission(self):
        card=self.post("card/new",mode="Topic Practice",skill="projection")
        aid=self.post("card/action",id=card["id"],action="equations",answers=[""])
        self.assertTrue(aid["equation_text"])
        self.assertEqual(aid["hints"],0)
        for profile in ("33","44"):
            exam=self.post("exam/new",profile=profile)
            self.assertEqual(len(exam["cards"]),int(profile))
            self.assertIsNone(exam["solutions"])
            for item in exam["cards"]:
                self.assertNotIn(item["spec"]["key"],CONCEPT_SKILLS)
                self.assertTrue(all(len(part["options"])>=2 for part in item["parts"]))
            item=exam["cards"][0]
            _,parts=content(item["spec"])
            saved=self.post("exam/action",id=exam["id"],index=0,target=1,
                            answers=[part.answer.shown() for part in parts],seconds=1,confidence="confident")
            self.assertIsNone(saved["solutions"])
            submitted=self.post("exam/action",id=exam["id"],index=1,submit=True,seconds=1)
            self.assertEqual(submitted["score"],1)
            self.assertEqual(len(submitted["solutions"]),int(profile))
        self.assertEqual(len(self.client.get("/api/status").json["exam_history"]),2)

    def test_assignment_practice_filters_grades_and_preserves_history(self):
        from assignment_bank import CATALOG
        for assignment in range(1,7):
            state=study.new_state()
            spec=study.select(state,"Assignment Practice",f"assignment:{assignment}")
            self.assertEqual(CATALOG[-spec["seed"]]["assignment"],assignment)
        self.assertIsNone(study.select(study.new_state(),"Assignment Practice","problem:999"))
        card=self.post("card/new",mode="Assignment Practice",filter="problem:609")
        self.assertEqual(card["spec"]["seed"],-609)
        self.assertEqual(len(card["parts"]),2)
        self.assertNotIn("solutions",card)
        _,parts=content(card["spec"])
        answers=[part.answer.example() for part in parts]
        saved=self.post("card/action",id=card["id"],action="reveal",answers=answers,confidence="confident")
        self.assertTrue(all(part["correct"] for part in saved["solutions"]))
        self.assertIn("Assignment 6",saved["source"])
        self.post("card/rate",id=card["id"],ratings=["correct"]*len(parts))
        exported=self.client.get("/api/export").json
        self.assertEqual(exported["progress"]["history"][-1]["seed"],-609)
        self.post("import",**exported)
        self.assertEqual(self.client.get("/api/export").json,exported)
        next_spec=study.select(exported["progress"],"Assignment Practice","assignment:6")
        self.assertNotEqual(next_spec["seed"],-609)


if __name__=="__main__":
    unittest.main()
