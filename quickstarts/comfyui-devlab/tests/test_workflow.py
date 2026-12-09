import json
from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[1]
FOX_PROMPT = (
    "A small coral-red glazed ceramic fox carrying a brass lantern beside a quiet Amsterdam canal "
    "at blue hour. Warm window reflections on the water, intricate glaze, cinematic close-up."
)


class WorkflowTests(unittest.TestCase):
    def test_graph_uses_fox_prompt_and_the_recorded_settings(self):
        workflow = json.loads((REPOSITORY / "workflows/z-image-turbo.json").read_text())
        definition, = workflow["definitions"]["subgraphs"]
        outer = next(node for node in workflow["nodes"] if node["type"] == definition["id"])
        inner = {node["type"]: node for node in definition["nodes"]}
        filenames = (
            "z_image_turbo_bf16.safetensors",
            "qwen_3_4b.safetensors",
            "ae.safetensors",
        )
        self.assertEqual(
            outer["widgets_values"],
            [FOX_PROMPT, 1024, 1024, 770658979533972, 8, *filenames],
        )
        self.assertEqual(outer["widgets_values_named"]["text"], FOX_PROMPT)
        self.assertEqual(inner["CLIPTextEncode"]["widgets_values"], [FOX_PROMPT])
        self.assertEqual(inner["KSampler"]["widgets_values"][:3], [770658979533972, "fixed", 8])
        for node_type, filename in zip(("UNETLoader", "CLIPLoader", "VAELoader"), filenames):
            self.assertEqual(inner[node_type]["widgets_values"][0], filename)
        self.assertTrue(any(node["type"] == "SaveImage" for node in workflow["nodes"]))
        self.assertIn(f"> {FOX_PROMPT}", (REPOSITORY / "README.md").read_text())


if __name__ == "__main__":
    unittest.main()
