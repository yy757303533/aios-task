import unittest

from backend.app.services.task_classifier import classify_task


class TaskClassifierTests(unittest.TestCase):
    def test_classifies_bug_verification(self):
        self.assertEqual(classify_task("验证 ZSTAC-84946 在 159 环境修复没").task_type, "bug_verification")

    def test_classifies_release_regression(self):
        self.assertEqual(classify_task("发版前测试更新的推理服务，检查 vllm").task_type, "release_regression")

    def test_classifies_automation_analysis(self):
        self.assertEqual(classify_task("分析 Jenkins 失败和 summary.tsv 结果").task_type, "automation_analysis")

    def test_defaults_to_bug_analysis_for_jira_or_tic(self):
        self.assertEqual(classify_task("看下 http://jira.zstack.io/browse/ZSTAC-84946").task_type, "bug_analysis")
        self.assertEqual(classify_task("分析这个 TIC 客户问题").task_type, "bug_analysis")


if __name__ == "__main__":
    unittest.main()
