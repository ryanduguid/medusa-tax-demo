import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch

import pipeline
from oa_client import OAClient


SAMPLE = Path(pipeline.__file__).parent / "samples" / "carts.json"


class PipelineErrorsTests(unittest.TestCase):
    def test_rejects_malformed_start_result_before_loading_a_skill(self):
        cases = [
            ([], "start must return an object"),
            ({"skills_to_load": [None]}, "skills_to_load must be an array of names"),
        ]
        for response, diagnostic in cases:
            with self.subTest(response=response):
                adapter = Mock(spec=OAClient)
                adapter.start.return_value = response
                with self.assertRaisesRegex(ValueError, diagnostic):
                    pipeline.run(str(SAMPLE), adapter)
                adapter.get_skill.assert_not_called()

    def test_live_without_authentication_exits_with_usage_error(self):
        with (
            patch("pipeline.OAClient", return_value=OAClient(token=None)),
            redirect_stderr(io.StringIO()) as error,
            self.assertRaises(SystemExit) as exit_status,
        ):
            pipeline.main(["pipeline.py", "--live"])

        self.assertEqual(exit_status.exception.code, 2)
        self.assertIn("--live requires OA_MCP_TOKEN", error.getvalue())
