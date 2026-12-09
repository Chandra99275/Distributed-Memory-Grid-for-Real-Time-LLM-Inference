import logging
from typing import Optional

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from config.settings import MODEL

logger = logging.getLogger("distributed-memory-grid.model")


class ModelLoader:
    """
    Loads and manages a language model.

    Responsibilities:
    - Load tokenizer.
    - Load pretrained language model.
    - Select CPU or CUDA device.
    - Generate text from prompts.
    - Release model resources.
    """

    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[str] = None
    ):
        self.model_name = model_name or MODEL.MODEL_NAME
        self.device = device or MODEL.DEVICE

        self.tokenizer = None
        self.model = None
        self.is_loaded = False

        self.max_new_tokens = MODEL.MAX_NEW_TOKENS
        self.temperature = MODEL.TEMPERATURE

        if self.device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA was selected, but no CUDA-enabled GPU is available."
            )

        self.torch_device = torch.device(self.device)

        logger.info(
            "ModelLoader initialized. Model: %s | Device: %s",
            self.model_name,
            self.device
        )

    def load_model(self):
        """Load the tokenizer and pretrained language model."""

        if self.is_loaded:
            logger.warning("Model is already loaded.")
            return self.model

        logger.info("Loading tokenizer: %s", self.model_name)

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                cache_dir=str(MODEL.MODEL_CACHE_DIR)
            )

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            logger.info("Loading language model: %s", self.model_name)

            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                cache_dir=str(MODEL.MODEL_CACHE_DIR),
                torch_dtype=(
                    torch.float16
                    if self.device == "cuda"
                    else torch.float32
                )
            )

            self.model.to(self.torch_device)
            self.model.eval()

            self.is_loaded = True

            logger.info(
                "Model loaded successfully on %s",
                self.device
            )

            return self.model

        except Exception:
            self.tokenizer = None
            self.model = None
            self.is_loaded = False

            logger.exception("Failed to load language model.")
            raise

    def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> str:
        """Generate text from a given prompt."""

        if not self.is_loaded:
            raise RuntimeError(
                "Model is not loaded. Call load_model() first."
            )

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        token_limit = max_new_tokens or self.max_new_tokens
        generation_temperature = (
            self.temperature if temperature is None else temperature
        )

        if token_limit < 1:
            raise ValueError("max_new_tokens must be at least 1.")

        if generation_temperature < 0:
            raise ValueError("Temperature cannot be negative.")

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt"
        ).to(self.torch_device)

        generation_args = {
            "max_new_tokens": token_limit,
            "pad_token_id": self.tokenizer.pad_token_id,
            "do_sample": generation_temperature > 0
        }

        if generation_temperature > 0:
            generation_args["temperature"] = generation_temperature

        logger.info("Generating response...")

        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                **generation_args
            )

        # Return only newly generated tokens, excluding the prompt.
        input_length = inputs["input_ids"].shape[1]
        generated_tokens = outputs[0][input_length:]

        response = self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens=True
        )

        logger.info("Text generation completed.")

        return response.strip()

    def get_model_info(self) -> dict:
        """Return model loading information."""

        return {
            "model_name": self.model_name,
            "device": self.device,
            "is_loaded": self.is_loaded,
            "model_type": (
                self.model.config.model_type
                if self.model is not None
                else None
            ),
            "parameter_count": (
                sum(
                    parameter.numel()
                    for parameter in self.model.parameters()
                )
                if self.model is not None
                else 0
            )
        }

    def unload_model(self):
        """Release model and tokenizer resources."""

        if not self.is_loaded:
            logger.warning("No model is currently loaded.")
            return

        del self.model
        del self.tokenizer

        self.model = None
        self.tokenizer = None
        self.is_loaded = False

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        logger.info("Model unloaded successfully.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    loader = ModelLoader()

    try:
        loader.load_model()

        print("\nMODEL INFORMATION")
        print("-----------------")
        print(loader.get_model_info())

        response = loader.generate(
            prompt="Explain distributed computing in simple words.",
            max_new_tokens=100
        )

        print("\nGENERATED RESPONSE")
        print("------------------")
        print(response)

    finally:
        loader.unload_model()