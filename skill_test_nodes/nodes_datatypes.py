"""
Covers: comfyui-node-datatypes
- IMAGE type operations (shape, clamp, batch)
- MASK type operations (invert, dim check, convert)
- LATENT type operations (dict copy, preserve keys)
- Custom types (io.Custom inline)
- @comfytype decorator
- AnyType wildcard
- MultiType (with and without widget override)
- Type conversion patterns (IMAGE <-> MASK, resize)
- Tensor safety (is not None)
- Histogram type
- VIDEO chroma subsampling (VideoFromComponents, get_chroma_subsampling)
- MODEL_STATE type (io.ModelState)
"""

import torch
import torch.nn.functional as F
from typing import Any
from fractions import Fraction
from comfy_api.latest import io, InputImpl, Types
from comfy_api.latest._io import comfytype, ComfyTypeIO


# --- datatypes: IMAGE operations ---
class SkillTest_ImageOps(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_ImageOps",
            display_name="[Test] IMAGE Operations",
            category="skill_tests/datatypes",
            inputs=[
                io.Image.Input("image"),
                io.Float.Input("brightness", default=1.5, min=0.0, max=3.0),
            ],
            outputs=[
                io.Image.Output("IMAGE"),
                io.String.Output("INFO"),
            ],
        )

    @classmethod
    def execute(cls, image, brightness):
        b, h, w, c = image.shape
        result = torch.clamp(image * brightness, 0.0, 1.0)
        info = f"batch={b}, height={h}, width={w}, channels={c}"
        return io.NodeOutput(result, info)


# --- datatypes: MASK operations ---
class SkillTest_MaskOps(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_MaskOps",
            display_name="[Test] MASK Operations",
            category="skill_tests/datatypes",
            inputs=[
                io.Mask.Input("mask"),
                io.Boolean.Input("invert", default=False),
            ],
            outputs=[
                io.Mask.Output("MASK"),
                io.Image.Output("IMAGE"),
            ],
        )

    @classmethod
    def execute(cls, mask, invert):
        # Ensure batch dim
        if mask.dim() == 2:
            mask = mask.unsqueeze(0)

        if invert:
            mask = 1.0 - mask

        # MASK [B,H,W] -> IMAGE [B,H,W,C]
        image_from_mask = mask.unsqueeze(-1).repeat(1, 1, 1, 3)

        return io.NodeOutput(mask, image_from_mask)


# --- datatypes: LATENT operations ---
class SkillTest_LatentOps(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_LatentOps",
            display_name="[Test] LATENT Operations",
            category="skill_tests/datatypes",
            inputs=[
                io.Latent.Input("latent"),
                io.Float.Input("scale", default=1.0, min=0.0, max=2.0),
            ],
            outputs=[
                io.Latent.Output("LATENT"),
                io.String.Output("INFO"),
            ],
        )

    @classmethod
    def execute(cls, latent, scale):
        samples = latent["samples"]  # [B, C, H, W]
        b, c, h, w = samples.shape

        # Always preserve extra keys when modifying
        result = latent.copy()
        result["samples"] = samples * scale

        info = f"batch={b}, channels={c}, latent_h={h}, latent_w={w}"
        return io.NodeOutput(result, info)


# --- datatypes: Custom type (io.Custom inline) ---
MyData = io.Custom("SKILL_TEST_DATA")


class SkillTest_CustomType(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_CustomType",
            display_name="[Test] Custom Type",
            category="skill_tests/datatypes",
            inputs=[
                io.String.Input("key", default="test"),
                io.Float.Input("value", default=1.0),
            ],
            outputs=[MyData.Output("MY_DATA")],
        )

    @classmethod
    def execute(cls, key, value):
        return io.NodeOutput({"key": key, "value": value})


class SkillTest_CustomTypeConsumer(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_CustomTypeConsumer",
            display_name="[Test] Custom Type Consumer",
            category="skill_tests/datatypes",
            inputs=[MyData.Input("data")],
            outputs=[io.String.Output("TEXT")],
        )

    @classmethod
    def execute(cls, data):
        return io.NodeOutput(f"key={data['key']}, value={data['value']}")


# --- datatypes: @comfytype decorator ---
@comfytype(io_type="SKILL_TEST_ADVANCED_DATA")
class AdvancedData(ComfyTypeIO):
    Type = dict[str, Any]


class SkillTest_ComfyType(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_ComfyType",
            display_name="[Test] @comfytype",
            category="skill_tests/datatypes",
            inputs=[io.String.Input("name", default="test")],
            outputs=[AdvancedData.Output("DATA")],
        )

    @classmethod
    def execute(cls, name):
        return io.NodeOutput({"name": name, "values": [1, 2, 3]})


# --- datatypes: AnyType wildcard ---
class SkillTest_AnyType(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_AnyType",
            display_name="[Test] AnyType",
            category="skill_tests/datatypes",
            inputs=[
                io.AnyType.Input("anything"),
            ],
            outputs=[io.String.Output("TEXT")],
        )

    @classmethod
    def execute(cls, anything):
        return io.NodeOutput(f"type={type(anything).__name__}")


# --- datatypes: MultiType (type list) ---
class SkillTest_MultiType(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_MultiType",
            display_name="[Test] MultiType",
            category="skill_tests/datatypes",
            inputs=[
                io.MultiType.Input("data",
                    types=[io.Image, io.Mask, io.Latent],
                    optional=True,
                ),
            ],
            outputs=[io.String.Output("TEXT")],
        )

    @classmethod
    def execute(cls, data=None):
        if data is None:
            return io.NodeOutput("no data")
        return io.NodeOutput(f"received type: {type(data).__name__}")


# --- datatypes: MultiType with widget override ---
class SkillTest_MultiTypeWidget(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_MultiTypeWidget",
            display_name="[Test] MultiType Widget",
            category="skill_tests/datatypes",
            inputs=[
                io.MultiType.Input(
                    io.Float.Input("value", default=1.0),
                    types=[io.Float, io.Int],
                ),
            ],
            outputs=[io.String.Output("TEXT")],
        )

    @classmethod
    def execute(cls, value):
        return io.NodeOutput(f"value={value} (type={type(value).__name__})")


# --- datatypes: Type conversion patterns ---
class SkillTest_TypeConvert(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_TypeConvert",
            display_name="[Test] Type Convert",
            category="skill_tests/datatypes",
            inputs=[
                io.Image.Input("image"),
                io.Int.Input("new_width", default=256, min=1, max=4096),
                io.Int.Input("new_height", default=256, min=1, max=4096),
            ],
            outputs=[
                io.Mask.Output("MASK"),
                io.Image.Output("RESIZED"),
            ],
        )

    @classmethod
    def execute(cls, image, new_width, new_height):
        # IMAGE [B,H,W,C] -> MASK [B,H,W] (luminance)
        mask = 0.299 * image[:, :, :, 0] + 0.587 * image[:, :, :, 1] + 0.114 * image[:, :, :, 2]

        # Resize image tensor
        resized = F.interpolate(
            image.permute(0, 3, 1, 2),  # [B,C,H,W] for interpolate
            size=(new_height, new_width), mode='bilinear', align_corners=False
        ).permute(0, 2, 3, 1)  # back to [B,H,W,C]

        return io.NodeOutput(mask, resized)


# --- datatypes: Tensor safety ---
# --- datatypes: Histogram type ---
class SkillTest_Histogram(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_Histogram",
            display_name="[Test] Histogram",
            category="skill_tests/datatypes",
            inputs=[
                io.Image.Input("image"),
                io.Int.Input("bins", default=256, min=2, max=256),
            ],
            outputs=[io.Histogram.Output("HISTOGRAM")],
        )

    @classmethod
    def execute(cls, image, bins=256):
        # Convert image to grayscale and compute histogram
        gray = image[0, :, :, :3].mean(dim=-1)
        hist = torch.histc(gray, bins=bins, min=0.0, max=1.0)
        return io.NodeOutput(hist.int().tolist())


class SkillTest_TensorSafety(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_TensorSafety",
            display_name="[Test] Tensor Safety",
            category="skill_tests/datatypes",
            inputs=[
                io.Image.Input("image"),
                io.Mask.Input("mask", optional=True),
            ],
            outputs=[io.Image.Output("IMAGE")],
        )

    @classmethod
    def execute(cls, image, mask=None):
        # CORRECT: use "is not None" for tensor checks
        if mask is not None:
            if mask.dim() == 2:
                mask = mask.unsqueeze(0)
            image = image * mask.unsqueeze(-1)

        # For boolean conditions on tensors, use .all() or .any()
        if (image > 0.5).any():
            image = torch.clamp(image, 0.0, 1.0)

        return io.NodeOutput(image)


# --- datatypes: VIDEO chroma subsampling (v0.49+) ---
class SkillTest_VideoChroma(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_VideoChroma",
            display_name="[Test] Video Chroma Subsampling",
            category="skill_tests/datatypes",
            inputs=[
                io.Image.Input("images"),
                io.Float.Input("fps", default=24.0, min=1.0, max=120.0),
                io.Combo.Input("chroma_subsampling", options=["auto", "444", "422", "420"], default="auto"),
                io.Int.Input("bit_depth", default=8, min=8, max=16, step=2),
            ],
            outputs=[io.Video.Output(), io.String.Output(display_name="info")],
        )

    @classmethod
    def execute(cls, images, fps, chroma_subsampling, bit_depth):
        video = InputImpl.VideoFromComponents(
            Types.VideoComponents(images=images, audio=None, frame_rate=Fraction(fps).limit_denominator(1000)),
            bit_depth=bit_depth,
            chroma_subsampling=None if chroma_subsampling == "auto" else chroma_subsampling,
        )
        info = (f"chroma={video.get_chroma_subsampling()} bit_depth={video.get_bit_depth()} "
                f"codecs={[c.value for c in Types.VideoCodec]} containers={[c.value for c in Types.VideoContainer]}")
        return io.NodeOutput(video, info)


# --- datatypes: MODEL_STATE (v0.49+) ---
class SkillTest_ModelStateInfo(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SkillTest_ModelStateInfo",
            display_name="[Test] Model State Info",
            category="skill_tests/datatypes",
            inputs=[io.ModelState.Input("model_state", optional=True)],
            outputs=[io.ModelState.Output(display_name="model_state"), io.String.Output(display_name="info")],
        )

    @classmethod
    def execute(cls, model_state=None):
        info = "no model_state connected" if model_state is None else f"model_state: {type(model_state).__name__}"
        return io.NodeOutput(model_state, info)
